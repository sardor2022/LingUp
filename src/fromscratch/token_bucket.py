"""
Distributed Token-Bucket Rate Limiter (from scratch)
=====================================================

Reference: Alex Xu, *System Design Interview – An Insider's Guide*, vol. I,
chapter 4 ("Design a Rate Limiter"); Stripe engineering blog,
"Scaling your API with rate limiters" (2017).

Why token bucket and not leaky-bucket or fixed-window?
------------------------------------------------------
* **Burst-friendly.** A user idle for a minute should be able to send a
  short burst of requests immediately — token bucket allows that, the
  leaky-bucket smoothing does not.
* **Constant memory per key.** Two scalars (token count + last-refill
  timestamp) instead of a sliding window of recent timestamps.
* **Atomic refill.** The refill formula is a pure function of (now,
  last_refill) so we can run it inside a single Lua script and avoid the
  classic check-then-set TOCTOU race that plagues naïve Python implementations
  using ``cache.get`` / ``cache.set``.

Algorithm
---------
For each rate-limit key (e.g. ``rl:ip:1.2.3.4``) we keep::

    tokens         : float       – fractional tokens currently in the bucket
    last_refill    : float epoch – timestamp of the last refill computation

On every request we:

1. Compute ``elapsed = now - last_refill``.
2. Refill the bucket: ``tokens = min(capacity, tokens + elapsed * refill_rate)``.
3. If ``tokens >= cost`` → allow, decrement ``tokens -= cost``.
   Otherwise → deny, return ``retry_after = (cost - tokens) / refill_rate``.
4. Persist ``(tokens, now)`` back to Redis with a TTL safely larger than the
   time it takes to refill a full bucket from empty.

All four steps run inside ONE Lua script (``_LUA``) which Redis executes
atomically — no other client can interleave a read between steps 1 and 4.

Public API
----------
::

    limiter = TokenBucketRateLimiter(capacity=20, refill_rate=2.0)
    decision = limiter.allow("ip:1.2.3.4", cost=1)
    if not decision.allowed:
        return 429, {"retry_after": decision.retry_after}
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Optional

import redis as redis_lib  # noqa: F401  (kept for explicit dependency declaration)
from django_redis import get_redis_connection

logger = logging.getLogger(__name__)


# -----------------------------------------------------------------------------
# Atomic Lua script – evaluated server-side inside Redis.
# KEYS[1] = bucket key
# ARGV[1] = capacity         (max tokens)
# ARGV[2] = refill_rate      (tokens / second)
# ARGV[3] = now              (unix epoch, seconds, float)
# ARGV[4] = cost             (tokens to consume, default 1)
# ARGV[5] = ttl              (key TTL in seconds)
#
# Returns:
#   { allowed (0/1), tokens_remaining, retry_after_seconds }
# -----------------------------------------------------------------------------
_LUA = """
local key       = KEYS[1]
local capacity  = tonumber(ARGV[1])
local rate      = tonumber(ARGV[2])
local now       = tonumber(ARGV[3])
local cost      = tonumber(ARGV[4])
local ttl       = tonumber(ARGV[5])

local data = redis.call('HMGET', key, 'tokens', 'last_refill')
local tokens      = tonumber(data[1])
local last_refill = tonumber(data[2])

if tokens == nil then
    tokens = capacity
    last_refill = now
end

-- Refill: tokens += elapsed * rate, capped at capacity
local elapsed = math.max(0, now - last_refill)
tokens = math.min(capacity, tokens + elapsed * rate)

local allowed = 0
local retry_after = 0
if tokens >= cost then
    tokens = tokens - cost
    allowed = 1
else
    retry_after = (cost - tokens) / rate
end

redis.call('HMSET', key, 'tokens', tokens, 'last_refill', now)
redis.call('EXPIRE', key, ttl)

return { allowed, tostring(tokens), tostring(retry_after) }
"""


@dataclass(frozen=True)
class RateLimitDecision:
    """Outcome of a single ``allow()`` call.

    Attributes
    ----------
    allowed : bool
        Whether the caller is permitted to proceed.
    tokens_remaining : float
        Number of tokens left in the bucket *after* this decision.
    retry_after : float
        If denied, seconds the caller must wait before they would have
        enough tokens for the same ``cost``. ``0`` when allowed.
    """

    allowed: bool
    tokens_remaining: float
    retry_after: float


class TokenBucketRateLimiter:
    """Distributed token-bucket rate limiter backed by Redis.

    Parameters
    ----------
    capacity : int
        Maximum tokens the bucket can hold (= maximum burst size).
    refill_rate : float
        Tokens added per second (= sustained throughput).
    key_prefix : str
        Namespace prefix for all keys in Redis.
    redis_alias : str
        Django-redis connection alias to use.

    Examples
    --------
    >>> limiter = TokenBucketRateLimiter(capacity=20, refill_rate=2.0)
    >>> decision = limiter.allow("ip:127.0.0.1")
    >>> decision.allowed
    True
    """

    def __init__(
        self,
        capacity: int = 20,
        refill_rate: float = 2.0,
        key_prefix: str = "rl",
        redis_alias: str = "default",
    ) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        if refill_rate <= 0:
            raise ValueError("refill_rate must be positive")

        self.capacity = capacity
        self.refill_rate = refill_rate
        self.key_prefix = key_prefix
        self._redis = get_redis_connection(redis_alias)

        # Pre-load the Lua script. SCRIPT LOAD returns a SHA1 that we can use
        # in subsequent EVALSHA calls – avoids re-sending the script body.
        self._script_sha: Optional[str] = None
        try:
            self._script_sha = self._redis.script_load(_LUA)
        except Exception as exc:  # pragma: no cover – Redis offline at boot
            logger.warning("Could not preload Lua script (%s) – will fall back to EVAL", exc)

    # ------------------------------------------------------------------ public
    def allow(self, identifier: str, cost: int = 1) -> RateLimitDecision:
        """Try to consume ``cost`` tokens for ``identifier``.

        Parameters
        ----------
        identifier : str
            Stable identifier of the caller (e.g. IP, user-id, API key).
        cost : int
            Number of tokens this request should consume (default 1).
            Use higher values to weight expensive endpoints.
        """
        if cost <= 0:
            raise ValueError("cost must be positive")

        key = f"{self.key_prefix}:{identifier}"
        now = time.time()
        # TTL large enough that an idle bucket fully refills before expiring.
        ttl = int(self.capacity / self.refill_rate * 2) + 1

        try:
            if self._script_sha is None:
                self._script_sha = self._redis.script_load(_LUA)
            raw = self._redis.evalsha(
                self._script_sha, 1, key,
                self.capacity, self.refill_rate, now, cost, ttl,
            )
        except redis_lib.exceptions.NoScriptError:
            # Redis was restarted – re-upload the script and retry once.
            self._script_sha = self._redis.script_load(_LUA)
            raw = self._redis.evalsha(
                self._script_sha, 1, key,
                self.capacity, self.refill_rate, now, cost, ttl,
            )
        except Exception as exc:
            # Fail-open: if Redis is unreachable we still want the API to
            # serve traffic (defence-in-depth at Nginx level remains).
            logger.error("Token bucket Redis error (%s) – failing open", exc)
            return RateLimitDecision(True, float(self.capacity), 0.0)

        allowed = bool(int(raw[0]))
        tokens_remaining = float(raw[1])
        retry_after = float(raw[2])
        return RateLimitDecision(allowed, tokens_remaining, retry_after)

    # ----------------------------------------------------------------- helpers
    def peek(self, identifier: str) -> float:
        """Return the current token count for ``identifier`` without consuming."""
        key = f"{self.key_prefix}:{identifier}"
        data = self._redis.hgetall(key)
        if not data:
            return float(self.capacity)
        tokens = float(data.get(b"tokens", self.capacity))
        last_refill = float(data.get(b"last_refill", time.time()))
        elapsed = max(0.0, time.time() - last_refill)
        return min(float(self.capacity), tokens + elapsed * self.refill_rate)

    def reset(self, identifier: str) -> None:
        """Manually empty a bucket – useful for administrative unblock."""
        key = f"{self.key_prefix}:{identifier}"
        self._redis.delete(key)
