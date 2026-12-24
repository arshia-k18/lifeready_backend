from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Scenario, ScenarioAction, DecisionRule, ScenarioAttempt
from .serializers import (
    ScenarioSerializer,
    ScenarioListSerializer,
    ScenarioAttemptSerializer,
    ScenarioAttemptCreateSerializer,
)
from apps.content_app.models import Course


class ScenarioListView(generics.ListAPIView):
    serializer_class = ScenarioListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Scenario.objects.filter(approval_status="published")


class ScenarioDetailView(generics.RetrieveAPIView):
    serializer_class = ScenarioSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = "id"

    def get_queryset(self):
        return Scenario.objects.filter(approval_status="published")


class ScenarioAttemptView(generics.CreateAPIView):
    serializer_class = ScenarioAttemptCreateSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        scenario_id = kwargs.get("scenario_id")
        try:
            scenario = Scenario.objects.get(id=scenario_id, approval_status="published")
        except Scenario.DoesNotExist:
            return Response({"detail": "Scenario not found.", "code": "not_found"}, status=status.HTTP_404_NOT_FOUND)

        chosen_action_id = serializer.validated_data["chosen_action_id"]
        time_to_decide = serializer.validated_data["time_to_decide_seconds"]

        try:
            action = ScenarioAction.objects.get(id=chosen_action_id, scenario=scenario)
        except ScenarioAction.DoesNotExist:
            return Response({"detail": "Invalid action.", "code": "invalid_action"}, status=status.HTTP_400_BAD_REQUEST)

        rules = DecisionRule.objects.filter(scenario_action=action)
        if not rules.exists():
            return Response({"detail": "No decision rule for this action.", "code": "no_rule"}, status=status.HTTP_400_BAD_REQUEST)

        rule = rules.first()
        score_delta = rule.score_delta

        attempt = ScenarioAttempt.objects.create(
            user=request.user,
            scenario=scenario,
            score=max(0, score_delta),
            stars=3 if score_delta >= 30 else (2 if score_delta >= 10 else 1),
            time_to_decide_seconds=time_to_decide,
        )

        return Response(
            {
                "node": rule.next_node,
                "feedback": rule.feedback,
                "feedback_en": rule.feedback_en,
                "score": attempt.score,
                "stars": attempt.stars,
                "xp_awarded": max(0, score_delta),
                "badge_earned": None,
            },
            status=status.HTTP_200_OK,
        )