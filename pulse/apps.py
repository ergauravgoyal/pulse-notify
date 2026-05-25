from django.apps import AppConfig


class PulseConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'pulse'

    def ready(self):
        try:
            from . import signals  # noqa: F401
        except Exception:
            pass
