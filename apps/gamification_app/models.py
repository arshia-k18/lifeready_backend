import uuid

from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Badge(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    name_en = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    icon_url = models.URLField(blank=True)
    xp_threshold = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "gamification_app"
        ordering = ["xp_threshold"]

    def __str__(self):
        return self.name


class UserBadge(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_badges")
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE, related_name="earned_by")
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "gamification_app"
        unique_together = [("user", "badge")]

    def __str__(self):
        return f"{self.user.email} earned {self.badge.code}"


class XPEvent(models.Model):
    SOURCE_CHOICES = [
        ("lesson", "Lesson"),
        ("scenario", "Scenario"),
        ("exam", "Exam"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="xp_events")
    xp_amount = models.IntegerField(default=0)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    source_id = models.UUIDField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "gamification_app"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.email} +{self.xp_amount} XP ({self.source})"


class Streak(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="streak")
    current_streak = models.PositiveIntegerField(default=0)
    longest_streak = models.PositiveIntegerField(default=0)
    last_activity_date = models.DateField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = "gamification_app"

    def __str__(self):
        return f"{self.user.email} streak: {self.current_streak}"


class ProgressSnapshot(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="progress_snapshots")
    completion_percent = models.FloatField(default=0.0)
    average_score = models.FloatField(default=0.0)
    retention_score = models.FloatField(default=0.0)
    weak_topics = models.JSONField(default=list)
    snapshot_date = models.DateField(auto_now_add=True)

    class Meta:
        app_label = "gamification_app"
        ordering = ["-snapshot_date"]

    def __str__(self):
        return f"{self.user.email} - {self.snapshot_date}"