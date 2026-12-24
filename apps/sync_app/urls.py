from django.urls import path
from .views import DownloadTaskListView, SyncProgressView

app_name = "sync_app"

urlpatterns = [
    path("sync/download-tasks/", DownloadTaskListView.as_view(), name="download-tasks"),
    path("sync/progress/", SyncProgressView.as_view(), name="sync-progress"),
]