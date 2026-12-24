from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from pathlib import Path

import random
import string

from .models import School, User, ConsentRecord, EmailVerification
from .serializers import (
    SchoolSerializer,
    UserSerializer,
    LoginSerializer,
    ConsentSerializer,
    ConsentCreateSerializer,
)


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
        msg.send(fail_silently=False)

        return Response({"detail": "code sent"}, status=status.HTTP_200_OK)


# ─────────────────────────────────────────────────────────────────────────────
# Verify code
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
        if rec is None:
            return Response(
                {"error": "کد نامعتبر است / invalid code"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        rec.verified = True
        rec.save()
        return Response(
            {"detail": "verified", "email": email},
            status=status.HTTP_200_OK,
        )


# ─────────────────────────────────────────────────────────────────────────────
# Register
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

        if not EmailVerification.objects.filter(email=email, verified=True).exists():
            return Response(
                {"error": "ایمیل تایید نشده است / email not verified"},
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
# Current user
# ─────────────────────────────────────────────────────────────────────────────
class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


# ─────────────────────────────────────────────────────────────────────────────
# Consent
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

        return Response({
            "detail": "Consent recorded.",
            "consent_required": not request.user.consent_given,
        }, status=status.HTTP_200_OK)

    def get(self, request, *args, **kwargs):
        consents = ConsentRecord.objects.filter(user=request.user)
        return Response(
            ConsentSerializer(consents, many=True).data,
            status=status.HTTP_200_OK,
        )