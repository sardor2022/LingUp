"""Celery application for LingUp – broker = Redis db 0, results = Redis db 0."""

from __future__ import annotations

import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "src.core.settings")

app = Celery("lingup")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
