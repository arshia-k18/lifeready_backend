from django.urls import path
from .views import TeacherDashboardView, ClassManagementView

app_name = "progress_app"

urlpatterns = [
    path('teacher/dashboard/', TeacherDashboardView.as_view(), name='teacher-dashboard'),
    path('teacher/classes/', ClassManagementView.as_view(), name='teacher-classes'),
]
