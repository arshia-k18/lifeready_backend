from rest_framework import serializers
from .models import (
    Lesson, MicroStep, QuizQuestion, QuizOption,
    LessonProgress, QuizAttempt,
    BookmarkFolder, BookmarkedStep,
)


class QuizOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizOption
        fields = ["id", "text", "text_en"]


class QuizQuestionSerializer(serializers.ModelSerializer):
    options = QuizOptionSerializer(many=True, read_only=True)

    class Meta:
        model = QuizQuestion
        fields = ["id", "index", "text", "text_en", "points", "options"]


class MicroStepSerializer(serializers.ModelSerializer):
    class Meta:
        model = MicroStep
        fields = ["id", "index", "step_type", "content", "media_url", "duration_seconds"]


class LessonSerializer(serializers.ModelSerializer):
    micro_steps = MicroStepSerializer(many=True, read_only=True)
    checkpoint_quiz = QuizQuestionSerializer(many=True, read_only=True, source="quiz_questions")

    class Meta:
        model = Lesson
        fields = [
            "id", "title", "title_en", "estimated_minutes", "micro_step_count",
            "is_locked", "content_version", "micro_steps", "checkpoint_quiz",
        ]


class LessonProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = LessonProgress
        fields = ["id", "micro_step_index", "state", "started_at", "completed_at", "updated_at"]


class LessonProgressUpdateSerializer(serializers.Serializer):
    micro_step_index = serializers.IntegerField(min_value=0)
    state = serializers.ChoiceField(choices=["locked", "available", "in_progress", "completed"])


class QuizAttemptSerializer(serializers.Serializer):
    answers = serializers.DictField(child=serializers.CharField(max_length=50))


class QuizAttemptResultSerializer(serializers.Serializer):
    score = serializers.IntegerField()
    passed = serializers.BooleanField()
    xp_awarded = serializers.IntegerField()
    lesson_completed = serializers.BooleanField()


class LessonListSerializer(serializers.ModelSerializer):
    progress_state = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = [
            "id", "number", "title", "title_en", "estimated_minutes",
            "micro_step_count", "is_locked", "progress_state",
        ]

    def get_progress_state(self, obj):
        # Use the prefetched map attached by the view (one query total for all lessons)
        progress_map = self.context.get("progress_map")
        if progress_map is not None:
            state = progress_map.get(obj.id)
            if state:
                return state
            return "available" if not obj.is_locked else "locked"

        # Fallback: request.user, but no per-lesson DB hit if user is anonymous
        request = self.context.get("request")
        if request and request.user and request.user.is_authenticated:
            progress = obj.progress_records.filter(user=request.user).first()
            if progress:
                return progress.state
        return "available" if not obj.is_locked else "locked"


class BookmarkFolderSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookmarkFolder
        fields = ["id", "name", "created_at"]


class BookmarkedStepSerializer(serializers.ModelSerializer):
    folder_name = serializers.CharField(source="folder.name", read_only=True)
    lesson_title = serializers.CharField(source="lesson.title", read_only=True)
    lesson_id = serializers.UUIDField(source="lesson.id", read_only=True)
    step_index = serializers.IntegerField(source="step.index", read_only=True)
    step_type = serializers.CharField(source="step.step_type", read_only=True)
    step_content = serializers.JSONField(source="step.content", read_only=True)
    step_media_url = serializers.CharField(source="step.media_url", read_only=True)

    class Meta:
        model = BookmarkedStep
        fields = [
            "id", "folder", "folder_name",
            "lesson", "lesson_id", "lesson_title",
            "step", "step_index", "step_type",
            "step_content", "step_media_url",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]