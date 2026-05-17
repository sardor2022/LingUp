from django.apps import AppConfig


class LessonConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "src.apps.lesson"

    def ready(self):
        import src.apps.lesson.signals
