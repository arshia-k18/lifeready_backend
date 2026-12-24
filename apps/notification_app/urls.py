from django.urls import path
from .views import FCMTokenView, NotificationListView

app_name = "notification_app"

urlpatterns = [
    path("notifications/fcm-token/", FCMTokenView.as_view(), name="fcm-token"),
    path("notifications/", NotificationListView.as_view(), name="notification-list"),
]