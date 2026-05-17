#!/bin/bash
# =============================================================================
#  LingUp – web container entrypoint
#  ---------------------------------------------------------------------------
#  Only web1 runs migrations / superuser-bootstrap / seed-loading.
#  web2+ wait for the readiness flag and skip those steps.
# =============================================================================
set -e

echo "🟢 Starting LingUp replica ${REPLICA_ID:-unknown}"

# -----------------------------------------------------------------------------
# Wait for Postgres (depends_on:condition has already done most of the work,
# but a small explicit retry loop guards against race conditions on cold boot)
# -----------------------------------------------------------------------------
until python -c "
import os, psycopg2
psycopg2.connect(
    dbname=os.environ['DB_NAME'],
    user=os.environ['DB_USER'],
    password=os.environ['DB_PASSWORD'],
    host=os.environ['DB_HOST'],
    port=os.environ['DB_PORT'],
)" 2>/dev/null; do
    echo "  waiting for postgres at ${DB_HOST}:${DB_PORT}..."
    sleep 2
done
echo "✅ postgres reachable"

# -----------------------------------------------------------------------------
# Migrations & seed are only run by replica web1
# -----------------------------------------------------------------------------
if [ -z "${SKIP_MIGRATIONS}" ]; then
    echo "🟢 Running migrations"
    python manage.py migrate --noinput

    echo "🟢 Checking for superuser"
    python manage.py shell <<'EOF'
from decouple import config
from django.contrib.auth import get_user_model

User = get_user_model()

email = config('DJANGO_SUPERUSER_EMAIL', default='admin@lingup.uz')
password = config('DJANGO_SUPERUSER_PASSWORD', default='ChangeMe123!')

if not User.objects.filter(email=email).exists():
    User.objects.create_superuser(email=email, password=password)
    print(f"  ✅ superuser '{email}' created")
else:
    print(f"  ℹ️  superuser '{email}' already exists")
EOF

    echo "🟢 Loading seed data (idempotent)"
    python manage.py seed_data || echo "  ⚠️  seed_data command not registered yet"

    echo "🟢 Collecting static files"
    python manage.py collectstatic --noinput
else
    echo "ℹ️  SKIP_MIGRATIONS=1 – this replica will not run migrations / seed"
fi

# -----------------------------------------------------------------------------
# Start ASGI server (uvicorn – needed for WebSocket consumers via Channels)
# -----------------------------------------------------------------------------
echo "✅ Setup complete – starting ASGI server on :8000"
exec uvicorn src.core.asgi:application \
    --host 0.0.0.0 \
    --port 8000 \
    --proxy-headers \
    --forwarded-allow-ips="*" \
    --workers 2
