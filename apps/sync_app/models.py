from django.db import models
import uuid


class DownloadTask(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey("auth_app.User", on_delete=models.CASCADE, related_name="download_tasks")
    task_type = models.CharField(max_length=50)  # voice_audio, lesson, scenario, video
    url = models.URLField()
    size_bytes = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, default="pending")  # pending/downloading/completed/failed
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "sync_app"


class SyncRecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey("auth_app.User", on_delete=models.CASCADE, related_name="sync_records")
    lesson_id = models.UUIDField(null=True, blank=True)
    micro_step_index = models.PositiveIntegerField(default=0)
    state = models.CharField(max_length=20)
    client_updated_at = models.DateTimeField(null=True, blank=True)
    server_updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = "sync_app"