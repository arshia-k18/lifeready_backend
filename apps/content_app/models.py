from django.db import models
import uuid


class Course(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    school = models.ForeignKey(
        "auth_app.School", on_delete=models.CASCADE, related_name="courses", null=True, blank=True
    )
    title = models.CharField(max_length=255)
    title_en = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    description_en = models.TextField(blank=True)
    age_group = models.CharField(max_length=20, default="child")
    estimated_minutes = models.PositiveIntegerField(default=180)
    content_version = models.CharField(max_length=50, default="v1.0")
    approval_status = models.CharField(
        max_length=30,
        default="draft",
        choices=[("draft", "Draft"), ("medically_reviewed", "Medically Reviewed"), ("published", "Published")],
    )
    is_locked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = "content_app"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Part(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="parts")
    number = models.PositiveIntegerField(default=1)
    title = models.CharField(max_length=255)
    title_en = models.CharField(max_length=255, blank=True)
    lessons_count = models.PositiveIntegerField(default=0)
    is_locked = models.BooleanField(default=True)
    content_version = models.CharField(max_length=50, default="v1.0")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "content_app"
        ordering = ["course", "number"]
        unique_together = [("course", "number")]

    def __str__(self):
        return f"{self.course.title} - Part {self.number}"