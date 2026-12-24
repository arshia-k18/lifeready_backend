from django.urls import path
from .views import (
    LessonDetailView,
    LessonProgressView,
    QuizAttemptView,
    QuizStatusView,
    PartLessonsView,
    CourseLessonsView,
    FolderListCreateView,
    FolderDetailView,
    BookmarkListCreateView,
    BookmarkDetailView,
)

app_name = "lesson_app"

urlpatterns = [
    path("lessons/<uuid:id>/", LessonDetailView.as_view(), name="lesson-detail"),
    path("lessons/<uuid:lesson_id>/progress/", LessonProgressView.as_view(), name="lesson-progress"),
    path("lessons/<uuid:lesson_id>/quiz/attempt/", QuizAttemptView.as_view(), name="quiz-attempt"),
    path("lessons/<uuid:lesson_id>/quiz/status/", QuizStatusView.as_view(), name="quiz-status"),
    path("parts/<uuid:part_id>/lessons/", PartLessonsView.as_view(), name="part-lessons"),
    path("courses/<uuid:course_id>/lessons/", CourseLessonsView.as_view(), name="course-lessons"),

    path("bookmarks/folders/", FolderListCreateView.as_view(), name="folder-list"),
    path("bookmarks/folders/<uuid:pk>/", FolderDetailView.as_view(), name="folder-detail"),
    path("bookmarks/", BookmarkListCreateView.as_view(), name="bookmark-list"),
    path("bookmarks/<uuid:pk>/", BookmarkDetailView.as_view(), name="bookmark-detail"),
]