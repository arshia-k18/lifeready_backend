from rest_framework import serializers
from .models import Badge, UserBadge, XPEvent, Streak, ProgressSnapshot


class BadgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Badge
        fields = ["id", "code", "name", "name_en", "description", "icon_url", "xp_threshold"]


class UserBadgeSerializer(serializers.ModelSerializer):
    badge = BadgeSerializer(read_only=True)

    class Meta:
        model = UserBadge
        fields = ["id", "badge", "earned_at"]


class XPEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = XPEvent
        fields = ["id", "xp_amount", "source", "source_id", "created_at"]


class StreakSerializer(serializers.ModelSerializer):
    class Meta:
        model = Streak
        fields = ["id", "current_streak", "longest_streak", "last_activity_date", "updated_at"]


class ProgressSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProgressSnapshot
        fields = [
            "id", "completion_percent", "average_score", "retention_score",
            "weak_topics", "snapshot_date",
        ]


class GamificationMeSerializer(serializers.Serializer):
    xp = serializers.IntegerField()
    level = serializers.IntegerField()
    streak_days = serializers.IntegerField()
    badges = BadgeSerializer(many=True)

    # New computed fields for the Progress page
    completed_lessons = serializers.IntegerField()
    total_lessons = serializers.IntegerField()
    completion_percent = serializers.IntegerField()
    average_score = serializers.FloatField(allow_null=True)