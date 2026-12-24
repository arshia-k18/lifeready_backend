from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .models import Badge, UserBadge, XPEvent, Streak, ProgressSnapshot
from .serializers import (
    BadgeSerializer, UserBadgeSerializer, XPEventSerializer,
    StreakSerializer, ProgressSnapshotSerializer, GamificationMeSerializer,
)

# pull from lesson_app for completion/average score
from apps.lesson_app.models import Lesson, LessonProgress, QuizAttempt

User = get_user_model()


class GamificationMeView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        user = request.user
        total_xp = sum(e.xp_amount for e in user.xp_events.all())
        level = max(1, total_xp // 100 + 1)
        streak = getattr(user, "streak", None)
        badges = UserBadge.objects.filter(user=user).select_related("badge")

        # Completion
        completed_lessons = LessonProgress.objects.filter(
            user=user, state="completed"
        ).count()
        total_lessons = Lesson.objects.count()
        completion_percent = (
            round(completed_lessons * 100 / total_lessons) if total_lessons else 0
        )

        # Average score from passed quiz attempts (falls back to None if none)
        attempts = QuizAttempt.objects.filter(user=user, passed=True)
        if attempts.exists():
            avg = sum(a.score for a in attempts) / attempts.count()
        else:
            avg = None

        data = {
            "xp": total_xp,
            "level": level,
            "streak_days": streak.current_streak if streak else 0,
            "badges": BadgeSerializer([ub.badge for ub in badges], many=True).data,
            "completed_lessons": completed_lessons,
            "total_lessons": total_lessons,
            "completion_percent": completion_percent,
            "average_score": avg,
        }
        return Response(GamificationMeSerializer(data).data, status=200)


class BadgeListView(generics.ListAPIView):
    queryset = Badge.objects.all()
    serializer_class = BadgeSerializer
    permission_classes = [IsAuthenticated]


class XPEventListView(generics.ListAPIView):
    serializer_class = XPEventSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return XPEvent.objects.filter(user=self.request.user)


class StreakView(generics.RetrieveAPIView):
    serializer_class = StreakSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user.streak


class ProgressSnapshotView(generics.ListAPIView):
    serializer_class = ProgressSnapshotSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ProgressSnapshot.objects.filter(user=self.request.user)