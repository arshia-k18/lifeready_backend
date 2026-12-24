from django.apps import AppConfig

class CmsAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.cms_app'
    verbose_name = 'CMS Content Authoring'