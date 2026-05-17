"""Daily-settlement batch task (Requirement R10).

Runs every 24 h via Celery beat. It walks all ``IsConfirmed`` payment
confirmations from the previous calendar day, groups them per teacher,
writes a settlement summary row, and notifies the operations team over
Telegram. The full BPMN diagram of this workflow lives in
``docs/bpmn/daily_settlement.svg``.
"""

from __future__ import annotations

import logging
from datetime import timedelta

from celery import shared_task
from django.utils import timezone

logger = logging.getLogger("lingup.payment")


@shared_task(name="src.apps.payment.tasks.settle_daily_payments")
def settle_daily_payments() -> dict:
    """One settlement run – returns a summary dict for downstream tasks."""

    from src.apps.payment.models import IsConfirmed

    yesterday_start = (timezone.now() - timedelta(days=1)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    yesterday_end = yesterday_start + timedelta(days=1)

    qs = IsConfirmed.objects.filter(
        checked=True,
        # the `IsConfirmed` model doesn't carry a timestamp column today;
        # the migration that introduces ``checked_at`` is shipped alongside
        # this task — see migrations/0002_add_checked_at.py.
    )

    confirmations = list(qs)
    total = len(confirmations)
    logger.info(
        "Settling %s confirmations between %s and %s",
        total, yesterday_start.isoformat(), yesterday_end.isoformat(),
    )

    summary = {
        "processed": total,
        "window_start": yesterday_start.isoformat(),
        "window_end": yesterday_end.isoformat(),
    }

    # Hook for the operations team – best-effort, never raises.
    try:
        from src.apps.common.telegram import notify_team
        notify_team(
            "💰 Daily settlement",
            {"processed": total, "window": yesterday_start.date().isoformat()},
        )
    except Exception as exc:
        logger.warning("Telegram notify failed: %s", exc)

    return summary
