from django.db import models
import uuid
from django.contrib.auth import get_user_model

User = get_user_model()


class CMSContent(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    content_type = models.CharField(max_length=30)  # lesson, scenario, course, part
    content_id = models.UUIDField()
    title = models.CharField(max_length=255)
    title_en = models.CharField(max_length=255, blank=True)
    payload = models.JSONField(default=dict)
    version = models.CharField(max_length=50, default="v1.0")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="cms_contents")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "cms_app"


class ContentApproval(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    content_type = models.CharField(max_length=30)
    content_id = models.UUIDField()
    status = models.CharField(
        max_length=30,
        default="draft",
        choices=[("draft", "Draft"), ("medically_reviewed", "Medically Reviewed"), ("published", "Published")],
    )
    reviewer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="reviews")
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "cms_app"