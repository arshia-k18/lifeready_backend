import uuid

from django.db import models
from django.contrib.auth import get_user_model
from apps.content_app.models import Course

User = get_user_model()


class Scenario(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    school = models.ForeignKey(
        "auth_app.School",
        on_delete=models.CASCADE,
        related_name="scenarios",
        null=True,
        blank=True,
    )
    target_course = models.ForeignKey(
        Course, on_delete=models.SET_NULL, null=True, blank=True, related_name="scenarios"
    )
    title = models.CharField(max_length=255)
    title_en = models.CharField(max_length=255, blank=True)
    age_group = models.CharField(max_length=20, default="teen")
    initial_situation = models.TextField()
    initial_situation_en = models.TextField(blank=True)
    scene_safety_hotspots = models.JSONField(default=list)
    scoring_criteria = models.JSONField(default=dict)
    learning_objectives = models.JSONField(default=list)
    content_version = models.CharField(max_length=50, default="v1.0")
    approval_status = models.CharField(
        max_length=30,
        default="draft",
        choices=[("draft", "Draft"), ("medically_reviewed", "Medically Reviewed"), ("published", "Published")],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = "scenario_app"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class ScenarioAction(models.Model):
    id = models.CharField(max_length=50, primary_key=True)  # e.g., "a1", "a2"
    scenario = models.ForeignKey(Scenario, on_delete=models.CASCADE, related_name="actions")
    text = models.CharField(max_length=255)
    text_en = models.CharField(max_length=255, blank=True)
    leads_to_node = models.CharField(max_length=100)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        app_label = "scenario_app"
        ordering = ["order"]
        unique_together = [("scenario", "id")]

    def __str__(self):
        return f"{self.scenario.title} - {self.id}"


class DecisionRule(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    scenario_action = models.ForeignKey(
        ScenarioAction, on_delete=models.CASCADE, related_name="decision_rules"
    )
    next_node = models.CharField(max_length=100)
    feedback = models.TextField()
    feedback_en = models.TextField(blank=True)
    score_delta = models.IntegerField(default=0)

    class Meta:
        app_label = "scenario_app"

    def __str__(self):
        return f"Rule for {self.scenario_action.id} -> {self.next_node}"


class ScenarioAttempt(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="scenario_attempts")
    scenario = models.ForeignKey(Scenario, on_delete=models.CASCADE, related_name="attempts")
    score = models.IntegerField(default=0)
    stars = models.IntegerField(default=0)
    time_to_decide_seconds = models.IntegerField(default=0)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "scenario_app"
        ordering = ["-completed_at"]

    def __str__(self):
        return f"{self.user.nickname} - {self.scenario.title} - {self.score}"