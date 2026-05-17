"""Health-check and readiness endpoints (Requirement R12).

The gateway uses ``/healthz`` for liveness probes, while ``/readyz`` confirms
that the database and Redis are both reachable before declaring the replica
ready to serve traffic.
"""

import os

from django.db import connection
from django.http import JsonResponse
from django_redis import get_redis_connection


def healthz(_request):
    """Liveness – the process is up. Cheap, no I/O."""
    return JsonResponse(
        {
            "status": "ok",
            "replica": os.environ.get("REPLICA_ID", "unknown"),
        }
    )


def readyz(_request):
    """Readiness – we can talk to Postgres and Redis."""
    failures = {}

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except Exception as exc:
        failures["postgres"] = str(exc)

    try:
        get_redis_connection("default").ping()
    except Exception as exc:
        failures["redis"] = str(exc)

    if failures:
        return JsonResponse({"status": "degraded", "failures": failures}, status=503)

    return JsonResponse(
        {
            "status": "ready",
            "replica": os.environ.get("REPLICA_ID", "unknown"),
            "checks": ["postgres", "redis"],
        }
    )
