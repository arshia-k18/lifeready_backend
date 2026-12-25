from datetime import timedelta

from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.db.models import Prefetch

from .models import (
    Lesson, MicroStep, QuizQuestion, QuizOption,
    LessonProgress, QuizAttempt,
    BookmarkFolder, BookmarkedStep,
)
from .serializers import (
    LessonSerializer,
    LessonProgressSerializer,
    LessonProgressUpdateSerializer,
    QuizAttemptSerializer,
    QuizAttemptResultSerializer,
    LessonListSerializer,
    BookmarkFolderSerializer,
    BookmarkedStepSerializer,
)

QUIZ_COOLDOWN = timedelta(hours=2)


def _get_user(request):
    if request.user and request.user.is_authenticated:
        return request.user
    return None


class LessonDetailView(generics.RetrieveAPIView):
    serializer_class = LessonSerializer
    permission_classes = [AllowAny]
    lookup_field = "id"

    def get_queryset(self):
        # Prefetch micro steps and quiz questions + their options in one query
        return Lesson.objects.prefetch_related(
            "micro_steps",
            Prefetch(
                "quiz_questions",
                queryset=QuizQuestion.objects.prefetch_related("options").order_by("index"),
            ),
        )


class LessonProgressView(generics.RetrieveUpdateAPIView):
    serializer_class = LessonProgressSerializer
    permission_classes = [AllowAny]

    def get_object(self):
        lesson_id = self.kwargs.get("lesson_id")
        lesson = get_object_or_404(Lesson, id=lesson_id)
        user = _get_user(self.request)
        if user is None:
            return None
        progress, _ = LessonProgress.objects.get_or_create(user=user, lesson=lesson)
        return progress

    def get(self, request, *args, **kwargs):
        if _get_user(request) is None:
            return Response({"micro_step_index": 0, "state": "available"},
                            status=status.HTTP_200_OK)
        return super().get(request, *args, **kwargs)

    def put(self, request, *args, **kwargs):
        if _get_user(request) is None:
            return Response({"error": "authentication required"},
                            status=status.HTTP_401_UNAUTHORIZED)
        serializer = LessonProgressUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        progress = self.get_object()
        progress.micro_step_index = serializer.validated_data["micro_step_index"]
        progress.state = serializer.validated_data["state"]
        if serializer.validated_data["state"] == "in_progress" and not progress.started_at:
            progress.started_at = timezone.now()
        if serializer.validated_data["state"] == "completed":
            progress.completed_at = timezone.now()
        progress.save()
        return Response(LessonProgressSerializer(progress).data, status=status.HTTP_200_OK)


class QuizStatusView(generics.GenericAPIView):
    """GET /lessons/<uuid:lesson_id>/quiz/status/ — cooldown info."""
    permission_classes = [AllowAny]

    def get(self, request, *args, **kwargs):
        lesson_id = self.kwargs.get("lesson_id")
        lesson = get_object_or_404(Lesson, id=lesson_id)
        user = _get_user(request)

        if user is None:
            return Response({"available": True, "retry_after_seconds": 0})

        last_attempt = (
            QuizAttempt.objects
            .filter(user=user, lesson=lesson)
            .order_by("-created_at")
            .first()
        )
        if last_attempt is None:
            return Response({"available": True, "retry_after_seconds": 0})

        elapsed = timezone.now() - last_attempt.created_at
        if elapsed >= QUIZ_COOLDOWN:
            return Response({"available": True, "retry_after_seconds": 0})

        remaining = QUIZ_COOLDOWN - elapsed
        return Response({
            "available": False,
            "retry_after_seconds": int(remaining.total_seconds()),
            "retry_after_minutes": int(remaining.total_seconds() // 60),
        })


class QuizAttemptView(generics.CreateAPIView):
    serializer_class = QuizAttemptSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        lesson_id = kwargs.get("lesson_id")
        lesson = get_object_or_404(Lesson, id=lesson_id)
        answers = serializer.validated_data.get("answers", {})

        user = _get_user(request)
        if user is None:
            return Response({"error": "authentication required"},
                            status=status.HTTP_401_UNAUTHORIZED)

        # ── 2-hour cooldown ──
        last_attempt = (
            QuizAttempt.objects
            .filter(user=user, lesson=lesson)
            .order_by("-created_at")
            .first()
        )
        if last_attempt is not None:
            elapsed = timezone.now() - last_attempt.created_at
            if elapsed < QUIZ_COOLDOWN:
                remaining = QUIZ_COOLDOWN - elapsed
                return Response(
                    {
                        "error": "آزمون هنوز در دسترس نیست / Quiz not available yet",
                        "retry_after_seconds": int(remaining.total_seconds()),
                        "retry_after_minutes": int(remaining.total_seconds() // 60),
                    },
                    status=status.HTTP_429_TOO_MANY_REQUESTS,
                )

        earned_points = 0
        total_points = 0
        # prefetch quiz questions + options once
        questions = lesson.quiz_questions.prefetch_related("options").all()
        for question in questions:
            total_points += question.points
            user_answer = answers.get(str(question.id))
            correct_option = None
            for opt in question.options.all():
                if opt.is_correct:
                    correct_option = opt
                    break
            if correct_option and user_answer == str(correct_option.id):
                earned_points += question.points

        if total_points == 0:
            score = 100
            passed = True
        else:
            score = int((earned_points / total_points) * 100)
            passed = score >= 60

        xp_awarded = 50 if passed else 10

        QuizAttempt.objects.create(
            user=user,
            lesson=lesson,
            score=score,
            passed=passed,
            xp_awarded=xp_awarded,
            lesson_completed=passed,
        )

        progress, _ = LessonProgress.objects.get_or_create(user=user, lesson=lesson)
        if passed:
            progress.state = "completed"
            progress.completed_at = timezone.now()
            progress.save()

            next_lesson = Lesson.objects.filter(
                part=lesson.part, number=lesson.number + 1
            ).first()

            if next_lesson:
                next_lesson.is_locked = False
                next_lesson.save()
                LessonProgress.objects.get_or_create(
                    user=user,
                    lesson=next_lesson,
                    defaults={"state": "available", "micro_step_index": 0},
                )
            else:
                next_part_lesson = (
                    Lesson.objects.filter(
                        part__course=lesson.part.course,
                        part__number=lesson.part.number + 1,
                    )
                    .order_by("number")
                    .first()
                )
                if next_part_lesson:
                    next_part_lesson.is_locked = False
                    next_part_lesson.save()

                    next_part = next_part_lesson.part
                    if next_part.is_locked:
                        next_part.is_locked = False
                        next_part.save()

                    LessonProgress.objects.get_or_create(
                        user=user,
                        lesson=next_part_lesson,
                        defaults={"state": "available", "micro_step_index": 0},
                    )

        return Response(
            {
                "score": score,
                "passed": passed,
                "xp_awarded": xp_awarded,
                "lesson_completed": passed,
            },
            status=status.HTTP_200_OK,
        )


class PartLessonsView(generics.ListAPIView):
    serializer_class = LessonListSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        part_id = self.kwargs["part_id"]
        return Lesson.objects.filter(part_id=part_id).order_by("number")

    def get_serializer_context(self):
        ctx = {"request": self.request}
        if self.request.user and self.request.user.is_authenticated:
            qs = self.get_queryset()
            progress_qs = (
                LessonProgress.objects
                .filter(user=self.request.user, lesson__in=qs)
                .values_list("lesson_id", "state")
            )
            ctx["progress_map"] = dict(progress_qs)
        return ctx

class CourseLessonsView(generics.ListAPIView):
    serializer_class = LessonListSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        course_id = self.kwargs["course_id"]
        return (
            Lesson.objects
            .filter(part__course_id=course_id)
            .order_by("part__number", "number")
        )

    def get_serializer_context(self):
        ctx = {"request": self.request}
        if self.request.user and self.request.user.is_authenticated:
            qs = self.get_queryset()
            progress_qs = (
                LessonProgress.objects
                .filter(user=self.request.user, lesson__in=qs)
                .values_list("lesson_id", "state")
            )
            ctx["progress_map"] = dict(progress_qs)
        return ctx


# ─────────────────────────────────────────────────────────────────────────────
# Bookmarks
# ─────────────────────────────────────────────────────────────────────────────
class FolderListCreateView(generics.ListCreateAPIView):
    serializer_class = BookmarkFolderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return BookmarkFolder.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class FolderDetailView(generics.RetrieveDestroyAPIView):
    serializer_class = BookmarkFolderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return BookmarkFolder.objects.filter(user=self.request.user)


class BookmarkListCreateView(generics.ListCreateAPIView):
    serializer_class = BookmarkedStepSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = (BookmarkedStep.objects
              .filter(user=self.request.user)
              .select_related("folder", "lesson", "step"))
        folder_id = self.request.query_params.get("folder")
        if folder_id:
            qs = qs.filter(folder_id=folder_id)
        return qs

    def create(self, request, *args, **kwargs):
        step_id = request.data.get("step")
        folder_id = request.data.get("folder")
        if not step_id or not folder_id:
            return Response({"error": "step and folder required"},
                            status=status.HTTP_400_BAD_REQUEST)

        existing = BookmarkedStep.objects.filter(
            user=request.user, step_id=step_id
        ).first()
        if existing:
            return Response(
                {"detail": "already bookmarked", "id": str(existing.id)},
                status=status.HTTP_200_OK,
            )

        try:
            step = MicroStep.objects.get(id=step_id)
        except MicroStep.DoesNotExist:
            return Response({"error": "step not found"},
                            status=status.HTTP_404_NOT_FOUND)

        try:
            folder = BookmarkFolder.objects.get(id=folder_id, user=request.user)
        except BookmarkFolder.DoesNotExist:
            return Response({"error": "folder not found"},
                            status=status.HTTP_404_NOT_FOUND)

        b = BookmarkedStep.objects.create(
            user=request.user, folder=folder, lesson=step.lesson, step=step,
        )
        return Response(
            BookmarkedStepSerializer(b).data,
            status=status.HTTP_201_CREATED,
        )


class BookmarkDetailView(generics.RetrieveDestroyAPIView):
    serializer_class = BookmarkedStepSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (BookmarkedStep.objects
                .filter(user=self.request.user)
                .select_related("folder", "lesson", "step"))