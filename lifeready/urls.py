from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.views.static import serve

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("apps.auth_app.urls")),
    path("api/", include("apps.content_app.urls")),
    path("api/", include("apps.lesson_app.urls")),
    path("api/", include("apps.scenario_app.urls")),
    path("api/", include("apps.gamification_app.urls")),
    path("api/", include("apps.sync_app.urls")),
    path("api/", include("apps.notification_app.urls")),
    path("api/", include("apps.cms_app.urls")),
    path("api/progress/", include("apps.progress_app.urls")),

    # Serve media files even when DEBUG=False (works on Render)
    re_path(r"^media/(?P<path>.*)$", serve, {
        "document_root": settings.MEDIA_ROOT,
    }),
]