from django.apps import AppConfig


class ObservabilityConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "src.apps.observability"
    label = "observability"

    def ready(self) -> None:  # pragma: no cover
        # Wire up OpenTelemetry tracing once Django has started.
        try:
            from src.apps.observability.tracing import init_tracing
            init_tracing()
        except Exception as exc:
            import logging
            logging.getLogger(__name__).warning(
                "OpenTelemetry not initialised (%s) – traces will be unavailable", exc,
            )
