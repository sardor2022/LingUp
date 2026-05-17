"""Unit tests for ``TokenBucketRateLimiter``.

We avoid mocking Redis because the limiter relies on the atomicity of
the Lua script. Instead we use the live Redis container provided by the
Compose stack (or by the CI ``services:`` block).
"""

from __future__ import annotations

import time

from django.test import TestCase, override_settings

from src.fromscratch.token_bucket import TokenBucketRateLimiter


@override_settings(CELERY_TASK_ALWAYS_EAGER=True)
class TokenBucketTests(TestCase):
    def setUp(self) -> None:
        # Use a distinct key prefix so tests don't collide with prod buckets.
        self.limiter = TokenBucketRateLimiter(
            capacity=5, refill_rate=10.0, key_prefix="rl:test",
        )
        # Reset state in case a prior test run leaked.
        self.limiter.reset("alice")
        self.limiter.reset("bob")

    def test_allows_initial_burst_up_to_capacity(self) -> None:
        for _ in range(5):
            self.assertTrue(self.limiter.allow("alice").allowed)
        self.assertFalse(self.limiter.allow("alice").allowed)

    def test_isolated_buckets_per_identifier(self) -> None:
        for _ in range(5):
            self.limiter.allow("alice")
        # Bob has a fresh bucket
        self.assertTrue(self.limiter.allow("bob").allowed)

    def test_refill_happens_over_time(self) -> None:
        # Exhaust Alice's bucket
        for _ in range(5):
            self.limiter.allow("alice")
        self.assertFalse(self.limiter.allow("alice").allowed)
        time.sleep(0.6)   # at 10 tokens/s we should have ~6 tokens back
        self.assertTrue(self.limiter.allow("alice").allowed)

    def test_retry_after_is_reported(self) -> None:
        for _ in range(5):
            self.limiter.allow("alice")
        decision = self.limiter.allow("alice")
        self.assertFalse(decision.allowed)
        # We need 1 token at 10 tok/s → ~0.1 s
        self.assertGreater(decision.retry_after, 0.0)
        self.assertLess(decision.retry_after, 0.2)

    def test_negative_cost_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.limiter.allow("alice", cost=0)

    def test_peek_does_not_consume(self) -> None:
        before = self.limiter.peek("alice")
        again = self.limiter.peek("alice")
        # The bucket only refills with time; two back-to-back peeks must be ~equal.
        self.assertAlmostEqual(before, again, delta=0.5)
