from rest_framework import serializers
from .models import Scenario, ScenarioAction, DecisionRule, ScenarioAttempt


class DecisionRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = DecisionRule
        fields = ["id", "next_node", "feedback", "feedback_en", "score_delta"]


class ScenarioActionSerializer(serializers.ModelSerializer):
    decision_rules = DecisionRuleSerializer(many=True, read_only=True)

    class Meta:
        model = ScenarioAction
        fields = ["id", "text", "text_en", "leads_to_node", "order", "decision_rules"]


class ScenarioSerializer(serializers.ModelSerializer):
    actions = ScenarioActionSerializer(many=True, read_only=True, source="scenarioaction_set")

    class Meta:
        model = Scenario
        fields = [
            "id",
            "title",
            "title_en",
            "age_group",
            "target_course_id",
            "initial_situation",
            "initial_situation_en",
            "scene_safety_hotspots",
            "scoring_criteria",
            "learning_objectives",
            "content_version",
            "approval_status",
            "actions",
        ]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["target_course_id"] = str(instance.target_course_id) if instance.target_course_id else None
        return data


class ScenarioListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Scenario
        fields = [
            "id",
            "title",
            "title_en",
            "age_group",
            "target_course_id",
            "content_version",
            "approval_status",
        ]


class ScenarioAttemptSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScenarioAttempt
        fields = ["id", "score", "stars", "time_to_decide_seconds", "completed_at"]


class ScenarioAttemptCreateSerializer(serializers.Serializer):
    chosen_action_id = serializers.CharField(max_length=50)
    time_to_decide_seconds = serializers.IntegerField(default=0)