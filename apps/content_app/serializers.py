from rest_framework import serializers
from .models import Course, Part


class CourseSerializer(serializers.ModelSerializer):
    parts_count = serializers.SerializerMethodField()
    estimated_minutes = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = [
            "id",
            "title",
            "title_en",
            "approval_status",
            "is_locked",
            "parts_count",
            "estimated_minutes",
        ]

    def get_parts_count(self, obj):
        return obj.parts.count()

    def get_estimated_minutes(self, obj):
        total = 0
        for part in obj.parts.all():
            for lesson in part.lessons.all():
                total += lesson.estimated_minutes or 0
        return total


class PartSerializer(serializers.ModelSerializer):
    lessons_count = serializers.SerializerMethodField()

    class Meta:
        model = Part
        fields = ["id", "number", "title", "is_locked", "lessons_count"]

    def get_lessons_count(self, obj):
        return obj.lessons.count()