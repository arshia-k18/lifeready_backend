from django.apps import AppConfig

class SyncAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.sync_app'
    verbose_name = 'Sync & Offline'