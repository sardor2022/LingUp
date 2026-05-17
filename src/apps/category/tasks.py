"""
Category-rating recompute (Requirement R10 + R6).

Every 30 minutes Celery beat triggers a rolling recompute of the average
star rating of every category and writes the result into a Redis cache
key. The hot endpoint ``GET /api/category/<id>/rating`` reads this cache
instead of running an ``AVG()`` aggregation against Postgres on every hit.

This is one half of the optimisation measurement reported in §7 of the
design report (cache-vs-cold-query speedup).
"""

from __future__ import annotations

import logging

from celery import shared_task
from django.core.cache import cache
from django.db.models import Avg

logger = logging.getLogger("lingup.category")


@shared_task(name="src.apps.category.tasks.recompute_category_ratings")
def recompute_category_ratings() -> int:
    """Refresh the cached average rating for every category."""

    from src.apps.category.models.category import Category
    from src.apps.category.models.category_rating import CategoryRating

    refreshed = 0
    for category in Category.objects.all().only("id"):
        avg = (
            CategoryRating.objects.filter(category=category)
            .aggregate(avg=Avg("rating"))["avg"]
            or 0.0
        )
        cache.set(f"category:rating:{category.id}", round(float(avg), 2), timeout=3600)
        refreshed += 1

    logger.info("Recomputed %s category ratings", refreshed)
    return refreshed
