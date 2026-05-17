from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

urlpatterns = [
    path("admin/", admin.site.urls),

    # Public API
    path("api/", include("src.api.urls")),

    # OpenAPI / Swagger (R4, R13)
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path(
        "api/schema/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),

    # Observability (R12)
    path("", include("django_prometheus.urls")),       # /metrics
    path("", include("src.apps.observability.urls")),  # /healthz, /readyz
]
