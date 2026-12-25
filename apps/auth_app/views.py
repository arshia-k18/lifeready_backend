from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.conf import settings
from django.core.cache import cache
from django.core.mail import EmailMultiAlternatives
from pathlib import Path
from datetime import timedelta

import random
import string
import threading
import logging

from .models import School, User, ConsentRecord, EmailVerification
from .serializers import (
    SchoolSerializer,
    UserSerializer,
    LoginSerializer,
    ConsentSerializer,
    ConsentCreateSerializer,
)


logger = logging.getLogger(__name__)

# Verification codes are valid for this long (must match the email text: "10 minutes")
VERIFICATION_CODE_TTL = timedelta(minutes=10)

# Per-user cache TTL for read endpoints (MeView, ConsentView.get)
USER_CACHE_TTL = 60  # seconds


def _send_email_async(msg):
    """Send an email in a background thread so the HTTP request returns immediately."""
    def _run():
        try:
            sent = msg.send(fail_silently=False)
            logger.info("Email sent to %s: %s", msg.to, sent)
            print(f"EMAIL SENT OK: {msg.to}")
        except Exception as e:
            logger.error("Email send failed to %s: %r", msg.to, e)
            print(f"EMAIL SEND FAILED: {e!r}")
    threading.Thread(target=_run, daemon=True).start()


# ─────────────────────────────────────────────────────────────────────────────
# School-code login (kept for later / legacy)
# ─────────────────────────────────────────────────────────────────────────────
class SchoolCodeLoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        school_code = serializer.validated_data["school_code"]
        national_id = serializer.validated_data["national_id"]

        school = get_object_or_404(School, code=school_code, active=True)
        user = get_object_or_404(User, national_id=national_id, school=school)

        refresh = RefreshToken.for_user(user)
        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "role": user.role,
            "user_id": str(user.id),
            "school_id": str(school.id),
            "consent_required": not user.consent_given,
        }, status=status.HTTP_200_OK)


# ─────────────────────────────────────────────────────────────────────────────
# Email verification: send 6-digit code (HTML + plain-text fallback)
# ─────────────────────────────────────────────────────────────────────────────
class SendVerificationCodeView(APIView):
    """POST /api/auth/send-code/   body: { email }"""
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        email = (request.data.get("email") or "").strip().lower()
        if not email:
            return Response(
                {"error": "ایمیل الزامی است / email required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if User.objects.filter(email__iexact=email).exists():
            return Response(
                {"error": "این ایمیل قبلاً ثبت شده است / email already registered"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Invalidate previous unverified codes for this email
        EmailVerification.objects.filter(email=email, verified=False).update(verified=True)

        code = "".join(random.choices(string.digits, k=6))
        EmailVerification.objects.create(email=email, code=code)

        # Render HTML template
        template_path = (
            Path(__file__).resolve().parent / "email_templates" / "verify_code.html"
        )
        if not template_path.exists():
            return Response(
                {"error": f"email template missing at {template_path}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        html_body = template_path.read_text(encoding="utf-8").replace("{{ code }}", code)

        plain_body = (
            f"کد تایید ثبت نام LifeReady: {code}\n"
            f"این کد تا ۱۰ دقیقه دیگر معتبر است.\n\n"
            f"Your LifeReady verification code: {code}\n"
            f"This code expires in 10 minutes."
        )

        msg = EmailMultiAlternatives(
            subject="کد تایید ثبت نام LifeReady",
            body=plain_body,
            from_email=getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@lifeready.app"),
            to=[email],
        )
        msg.attach_alternative(html_body, "text/html")

        # Send in background so the API responds immediately
        _send_email_async(msg)

        return Response({"detail": "code sent"}, status=status.HTTP_200_OK)


# ─────────────────────────────────────────────────────────────────────────────
# Verify code  (now enforces 10-minute expiry)
# ─────────────────────────────────────────────────────────────────────────────
class VerifyCodeView(APIView):
    """POST /api/auth/verify-code/   body: { email, code }"""
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        email = (request.data.get("email") or "").strip().lower()
        code = (request.data.get("code") or "").strip()

        rec = (
            EmailVerification.objects
            .filter(email=email, code=code, verified=False)
            .order_by("-created_at")
            .first()
        )

        # Reject if missing OR expired
        if rec is None or rec.created_at < timezone.now() - VERIFICATION_CODE_TTL:
            return Response(
                {"error": "کد نامعتبر یا منقضی است / invalid or expired code"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        rec.verified = True
        rec.save()
        return Response(
            {"detail": "verified", "email": email},
            status=status.HTTP_200_OK,
        )


# ─────────────────────────────────────────────────────────────────────────────
# Register  (now requires a *recent* verified record)
# ─────────────────────────────────────────────────────────────────────────────
class RegisterView(APIView):
    """POST /api/auth/register/   body: { email, password }"""
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        email = (request.data.get("email") or "").strip().lower()
        password = request.data.get("password") or ""

        if not email or not password:
            return Response(
                {"error": "ایمیل و رمز عبور الزامی است / email and password required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if User.objects.filter(email__iexact=email).exists():
            return Response(
                {"error": "این ایمیل قبلاً ثبت شده است / email already registered"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        fresh_cutoff = timezone.now() - VERIFICATION_CODE_TTL
        verified = (
            EmailVerification.objects
            .filter(email=email, verified=True, created_at__gte=fresh_cutoff)
            .exists()
        )
        if not verified:
            return Response(
                {"error": "ایمیل تایید نشده یا تایید منقضی شده است / email not verified or verification expired"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = User.objects.create_user(
            email=email,
            password=password,
        )

        refresh = RefreshToken.for_user(user)
        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "role": user.role,
            "user_id": str(user.id),
            "consent_required": not user.consent_given,
        }, status=status.HTTP_201_CREATED)


# ─────────────────────────────────────────────────────────────────────────────
# Email + password login
# ─────────────────────────────────────────────────────────────────────────────
class EmailLoginView(APIView):
    """POST /api/auth/login/   body: { email, password }"""
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        email = (request.data.get("email") or "").strip().lower()
        password = request.data.get("password") or ""

        user = authenticate(request, username=email, password=password)
        if user is None:
            return Response(
                {"error": "ایمیل یا رمز عبور اشتباه است / invalid email or password"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        refresh = RefreshToken.for_user(user)
        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "role": user.role,
            "user_id": str(user.id),
            "consent_required": not user.consent_given,
        }, status=status.HTTP_200_OK)


# ─────────────────────────────────────────────────────────────────────────────
# Current user  (GET cached 60s per user; PUT busts the cache)
# ─────────────────────────────────────────────────────────────────────────────
class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user

    def retrieve(self, request, *args, **kwargs):
        cache_key = f"me_user_{request.user.id}"
        cached = cache.get(cache_key)
        if cached is not None:
            return Response(cached)

        data = self.get_serializer(request.user).data
        cache.set(cache_key, data, timeout=USER_CACHE_TTL)
        return Response(data)

    def update(self, request, *args, **kwargs):
        response = super().update(request, *args, **kwargs)
        cache.delete(f"me_user_{request.user.id}")
        return response

    def partial_update(self, request, *args, **kwargs):
        response = super().partial_update(request, *args, **kwargs)
        cache.delete(f"me_user_{request.user.id}")
        return response


# ─────────────────────────────────────────────────────────────────────────────
# Consent  (GET cached 60s per user; POST busts the cache)
# ─────────────────────────────────────────────────────────────────────────────
class ConsentView(generics.GenericAPIView):
    serializer_class = ConsentCreateSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        consent_type = serializer.validated_data["consent_type"]
        given = serializer.validated_data["consent_given"]

        ConsentRecord.objects.update_or_create(
            user=request.user,
            consent_type=consent_type,
            defaults={"given": given},
        )
        if given:
            request.user.consent_given = True
            request.user.consent_at = timezone.now()
            request.user.save()

        # Bust caches that depend on consent state
        cache.delete(f"consent_user_{request.user.id}")
        cache.delete(f"me_user_{request.user.id}")

        return Response({
            "detail": "Consent recorded.",
            "consent_required": not request.user.consent_given,
        }, status=status.HTTP_200_OK)

    def get(self, request, *args, **kwargs):
        cache_key = f"consent_user_{request.user.id}"
        cached = cache.get(cache_key)
        if cached is not None:
            return Response(cached)

        consents = ConsentRecord.objects.filter(user=request.user)
        data = ConsentSerializer(consents, many=True).data
        cache.set(cache_key, data, timeout=USER_CACHE_TTL)
        return Response(data)