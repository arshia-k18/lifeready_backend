from django.db import models
import uuid


class FCMToken(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey("auth_app.User", on_delete=models.CASCADE, related_name="fcm_tokens")
    token = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "notification_app"


class Notification(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey("auth_app.User", on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=255)
    title_en = models.CharField(max_length=255, blank=True)
    body = models.TextField()
    body_en = models.TextField(blank=True)
    read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "notification_app"
        ordering = ["-created_at"]