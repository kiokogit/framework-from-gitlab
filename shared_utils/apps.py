from django.apps import AppConfig


class SharedUtilsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'shared_utils'

    def ready(self):
        import shared_utils.views  # noqa

