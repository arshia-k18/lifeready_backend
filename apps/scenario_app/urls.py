from django.urls import path
from .views import ScenarioListView, ScenarioDetailView, ScenarioAttemptView

app_name = "scenario_app"

urlpatterns = [
    path("scenarios/", ScenarioListView.as_view(), name="scenario-list"),
    path("scenarios/<uuid:id>/", ScenarioDetailView.as_view(), name="scenario-detail"),
    path("scenarios/<uuid:scenario_id>/attempt/", ScenarioAttemptView.as_view(), name="scenario-attempt"),
]