from django.urls import path
from .views import (
    GamificationMeView, BadgeListView, XPEventListView, StreakView, ProgressSnapshotView,
)

app_name = "gamification_app"

urlpatterns = [
    path("gamification/me/", GamificationMeView.as_view(), name="gamification-me"),
    path("gamification/badges/", BadgeListView.as_view(), name="badge-list"),
    path("gamification/xp-events/", XPEventListView.as_view(), name="xp-event-list"),
    path("gamification/streak/", StreakView.as_view(), name="streak"),
    path("gamification/progress/", ProgressSnapshotView.as_view(), name="progress-snapshot"),
]