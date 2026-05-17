"""OpenTelemetry bootstrap (Requirement R12).

All HTTP requests, DB queries, Redis calls and Celery tasks are instrumented
and exported via OTLP gRPC to the Tempo container declared in
``docker-compose.yml``.

If the optional ``opentelemetry-*`` packages are absent (e.g. during unit
tests or in stripped-down dev environments) the module degrades gracefully
without raising.
"""

from __future__ import annotations

import os
import logging

logger = logging.getLogger(__name__)


def init_tracing() -> None:  # pragma: no cover – integration code
    """Wire up OpenTelemetry SDK + auto-instrumentations."""
    try:
        from opentelemetry import trace
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor
        from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
        from opentelemetry.instrumentation.django import DjangoInstrumentor
        from opentelemetry.instrumentation.psycopg2 import Psycopg2Instrumentor
        from opentelemetry.instrumentation.redis import RedisInstrumentor
        from opentelemetry.instrumentation.celery import CeleryInstrumentor
    except ImportError as exc:
        logger.info("OpenTelemetry SDK not installed (%s) – skipping init", exc)
        return

    resource = Resource.create(
        {
            "service.name": "lingup-api",
            "service.namespace": "lingup",
            "service.instance.id": os.environ.get("REPLICA_ID", "unknown"),
            "deployment.environment": os.environ.get("ENV", "production"),
        }
    )

    provider = TracerProvider(resource=resource)
    endpoint = os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT", "http://tempo:4317")
    exporter = OTLPSpanExporter(endpoint=endpoint, insecure=True)
    provider.add_span_processor(BatchSpanProcessor(exporter))
    trace.set_tracer_provider(provider)

    DjangoInstrumentor().instrument(is_sql_commentor_enabled=True)
    Psycopg2Instrumentor().instrument(skip_dep_check=True)
    RedisInstrumentor().instrument()
    CeleryInstrumentor().instrument()

    logger.info("OpenTelemetry initialised – exporting to %s", endpoint)
