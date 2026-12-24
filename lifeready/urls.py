from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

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
    path('api/progress/', include('apps.progress_app.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

