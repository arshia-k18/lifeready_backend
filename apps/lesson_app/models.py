import uuid

from django.db import models
from django.contrib.auth import get_user_model
from apps.content_app.models import Part
from django.conf import settings

User = get_user_model()


class Lesson(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    part = models.ForeignKey(Part, on_delete=models.CASCADE, related_name="lessons")
    number = models.PositiveIntegerField(default=1)
    title = models.CharField(max_length=255)
    title_en = models.CharField(max_length=255, blank=True)
    estimated_minutes = models.PositiveIntegerField(default=30)
    micro_step_count = models.PositiveIntegerField(default=0)
    is_locked = models.BooleanField(default=True)
    content_version = models.CharField(max_length=50, default="v1.0")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = "lesson_app"
        ordering = ["part", "number"]
        unique_together = [("part", "number")]

    def __str__(self):
        return f"{self.part.title} - Lesson {self.number}"


class MicroStep(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="micro_steps")
    index = models.PositiveIntegerField(default=1)
    step_type = models.CharField(
        max_length=20,
        default="text",
        choices=[
            ("text", "Text"), ("voice", "Voice"), ("image", "Image"),
            ("video", "Video"), ("animation", "Animation"),
        ],
    )
    content = models.JSONField(default=dict)
    media_url = models.URLField(blank=True)
    duration_seconds = models.PositiveIntegerField(default=0)

    class Meta:
        app_label = "lesson_app"
        ordering = ["lesson", "index"]
        unique_together = [("lesson", "index")]

    def __str__(self):
        return f"{self.lesson.title} - Step {self.index}"


class QuizQuestion(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="quiz_questions")
    index = models.PositiveIntegerField(default=1)
    text = models.CharField(max_length=500)
    text_en = models.CharField(max_length=500, blank=True)
    points = models.PositiveIntegerField(default=1)

    class Meta:
        app_label = "lesson_app"
        ordering = ["lesson", "index"]

    def __str__(self):
        return f"Q{self.index} - {self.lesson.title}"


class QuizOption(models.Model):
    id = models.CharField(max_length=50, primary_key=True)
    quiz_question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE, related_name="options")
    text = models.CharField(max_length=255)
    text_en = models.CharField(max_length=255, blank=True)
    is_correct = models.BooleanField(default=False)

    class Meta:
        app_label = "lesson_app"

    def __str__(self):
        return f"{self.id} - {self.text}"


class LessonProgress(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="lesson_progress")
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="progress_records")
    micro_step_index = models.PositiveIntegerField(default=0)
    state = models.CharField(
        max_length=20,
        default="locked",
        choices=[
            ("locked", "Locked"), ("available", "Available"),
            ("in_progress", "In Progress"), ("completed", "Completed"),
        ],
    )
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = "lesson_app"
        unique_together = [("user", "lesson")]

    def __str__(self):
        return f"{self.user.email} - {self.lesson.title} - {self.state}"


class QuizAttempt(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="quiz_attempts")
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="quiz_attempts")
    score = models.IntegerField(default=0)
    passed = models.BooleanField(default=False)
    xp_awarded = models.IntegerField(default=0)
    lesson_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "lesson_app"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.email} - {self.lesson.title} - {self.score}"


class BookmarkFolder(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookmark_folders",
    )
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "lesson_app"
        ordering = ["created_at"]
        unique_together = [("user", "name")]

    def __str__(self):
        return f"{self.user.email} — {self.name}"


class BookmarkedStep(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookmarks",
    )
    folder = models.ForeignKey(
        BookmarkFolder,
        on_delete=models.CASCADE,
        related_name="bookmarks",
    )
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="bookmarks",
    )
    step = models.ForeignKey(
        MicroStep,
        on_delete=models.CASCADE,
        related_name="bookmarks",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "lesson_app"
        ordering = ["-created_at"]
        unique_together = [("user", "step")]

    def __str__(self):
        return f"{self.user.email} — {self.lesson.title} #{self.step.index}"