from django.urls import path
from .views import CourseListView, CourseDetailView, PartListView

app_name = "content_app"

urlpatterns = [
    path("courses/", CourseListView.as_view(), name="course-list"),
    path("courses/<uuid:id>/", CourseDetailView.as_view(), name="course-detail"),
    path("courses/<uuid:course_id>/parts/", PartListView.as_view(), name="part-list"),
]