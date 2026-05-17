from django.apps import AppConfig


class CourseConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "src.apps.course"

    def ready(self):
        import src.apps.course.signals
