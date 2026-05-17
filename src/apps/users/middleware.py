"""
LingUp request-throttling middleware
=====================================

This middleware is the production integration point of the two from-scratch
system-design components developed for Requirement R11:

* :class:`src.fromscratch.token_bucket.TokenBucketRateLimiter` decides
  whether each incoming request gets a token.
* :class:`src.fromscratch.bloom_filter.CountingBloomFilter` provides an
  O(1) pre-check against a fast-growing block-list of abusive IPs without
  hitting Redis with a per-key lookup.

Why this combination?
---------------------
The Bloom filter is consulted **first** — if the IP is *probably* on the
block-list, we short-circuit to a 403 without touching the token bucket.
For the 99 % of requests that pass the filter (no false negatives ever)
we then ask the token-bucket whether to admit the request.
"""

from __future__ import annotations

import logging
import warnings

from django.conf import settings
from django.core.cache import CacheKeyWarning
from django.http import JsonResponse

from src.apps.users.utils import get_client_ip
from src.fromscratch.bloom_filter import CountingBloomFilter
from src.fromscratch.token_bucket import TokenBucketRateLimiter

logger = logging.getLogger(__name__)


class PostRateLimitMiddleware:
    """Throttle abusive clients with a token bucket + Bloom filter blocklist.

    The middleware applies different bucket parameters per HTTP verb:

    * GET / HEAD       — generous (60 r/s burst, 30 r/s sustained)
    * POST / PUT /     — strict   (20 r/s burst,  2 r/s sustained)
      PATCH / DELETE
    """

    BOT_KEYWORDS = [
        "spider", "crawl", "scrapy", "python-requests",
        "httpclient", "wget", "curl",
    ]
    SAFE_HOSTS = ["api.telegram.org"]
    SAFE_IPS = {"127.0.0.1", "172.17.0.1", "172.19.0.1"}
    BLOCK_TTL_SECONDS = 3600  # one hour after the last violation

    def __init__(self, get_response):
        self.get_response = get_response
        warnings.simplefilter("ignore", CacheKeyWarning)

        # Two-tier bucket profiles – tune from settings if needed.
        self._bucket_read = TokenBucketRateLimiter(
            capacity=60, refill_rate=30.0, key_prefix="rl:r",
        )
        self._bucket_write = TokenBucketRateLimiter(
            capacity=20, refill_rate=2.0, key_prefix="rl:w",
        )

        # Bloom filter for the IP block-list. Sized for 100 k unique blocked
        # IPs at 1 % false-positive rate (≈ 120 KB of Redis hash memory).
        self._blocklist = CountingBloomFilter(
            name="ip_blocklist", capacity=100_000, error_rate=0.01,
        )

    # ------------------------------------------------------------------ entry
    def __call__(self, request):
        ip = get_client_ip(request) or "unknown"

        # 1) Trusted local traffic – skip everything
        if ip in self.SAFE_IPS or request.get_host() in self.SAFE_HOSTS:
            return self.get_response(request)

        # 2) O(1) block-list pre-check (Bloom filter, may yield false positives)
        try:
            if ip in self._blocklist:
                # Confirm with the canonical Redis key to avoid false-positive bans.
                if self._bucket_write.peek(ip) == 0:
                    logger.warning("[BloomBlock] %s confirmed-blocked", ip)
                    return JsonResponse(
                        {"detail": "Your IP is temporarily blocked."},
                        status=403,
                    )
        except Exception as exc:
            logger.error("[BloomError] %s", exc)

        # 3) Bot fingerprinting – outright reject classic crawlers (prod only)
        ua = request.META.get("HTTP_USER_AGENT", "").lower()
        if not settings.DEBUG and any(kw in ua for kw in self.BOT_KEYWORDS):
            self._blocklist.add(ip)
            logger.warning("[BotBlock] %s ua=%r", ip, ua)
            return JsonResponse({"detail": "Bot traffic not allowed."}, status=403)

        # 4) Token-bucket decision (different bucket per HTTP verb)
        bucket = self._bucket_write if request.method in {
            "POST", "PUT", "PATCH", "DELETE",
        } else self._bucket_read

        decision = bucket.allow(ip)

        if not decision.allowed:
            logger.warning(
                "[RateLimit] denied ip=%s method=%s retry_after=%.2fs",
                ip, request.method, decision.retry_after,
            )
            # Add to the Bloom blocklist – avoids hammering Redis on follow-ups.
            self._blocklist.add(ip)
            response = JsonResponse(
                {
                    "detail": "Too many requests.",
                    "retry_after": round(decision.retry_after, 2),
                },
                status=429,
            )
            response["Retry-After"] = str(int(decision.retry_after) + 1)
            response["X-RateLimit-Remaining"] = "0"
            return response

        # Reset Bloom membership when a previously-blocked IP starts behaving.
        # We only do this on every 50th allowed request to keep overhead low.
        if int(decision.tokens_remaining) % 50 == 0:
            try:
                if ip in self._blocklist:
                    self._blocklist.remove(ip)
            except Exception:
                pass

        response = self.get_response(request)
        # Surface rate-limit state to clients (RFC draft-ietf-httpapi-ratelimit-headers).
        response["X-RateLimit-Remaining"] = str(int(decision.tokens_remaining))
        return response
