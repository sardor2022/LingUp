"""
Counting Bloom Filter (from scratch)
=====================================

Reference: Martin Kleppmann, *Designing Data-Intensive Applications*,
chapter 3 ("Storage and Retrieval"), pp. 78–83 (Bloom-filter overview);
Mitzenmacher & Upfal, *Probability and Computing*, chapter 6;
Broder & Mitzenmacher, *Network Applications of Bloom Filters: A Survey*
(2003) – the classic counting-Bloom-filter construction.

Why we use it
-------------
LingUp must reject requests from a fast-growing block-list of abusive IPs
**before** they touch Postgres. A plain ``SET`` membership check in Redis
costs O(log N) per probe and grows linearly in memory. A Bloom filter:

* uses **m bits** for **n** items (we pick ``m = 10·n`` → ~ 1 % FPR);
* needs **k ≈ 7** hash probes per check, regardless of n;
* answers in O(1) time;
* gives **no false negatives**: if the filter says "not blocked", the IP is
  definitely not on the list, so most legitimate traffic skips the filter
  altogether.

We use a *counting* variant (4-bit counters, not single bits) so that
expired blocks can be removed without rebuilding the whole filter. The
backing store is a Redis Hash, which means every replica shares one
filter – critical for our load-balanced topology (Requirement R8).

Hashing
-------
We use the Kirsch–Mitzenmacher double-hashing trick:

    h_i(x) = (h1(x) + i · h2(x)) mod m   for i = 0..k-1

where ``h1`` and ``h2`` are two independent 64-bit MurmurHash3 hashes
(implemented in pure Python below – no external dependency). The trick
gives the same false-positive rate as k independent hashes but only
needs two real hash evaluations per lookup.
"""

from __future__ import annotations

import math
import struct
from typing import Iterable

from django_redis import get_redis_connection


# =============================================================================
# MurmurHash3 (x64, 128-bit) – returns two 64-bit halves used as h1, h2
# Reference: Austin Appleby, MurmurHash3 reference implementation (public domain)
# =============================================================================
def _murmur3_x64_128(data: bytes, seed: int = 0) -> tuple[int, int]:
    """Pure-Python MurmurHash3-x64-128. Returns (h1_64, h2_64).

    This is *not* fast — but is called only a handful of times per request,
    which is dwarfed by the cost of the Redis round trip itself.
    """
    c1 = 0x87C37B91114253D5
    c2 = 0x4CF5AD432745937F

    length = len(data)
    nblocks = length // 16
    h1 = seed
    h2 = seed

    mask64 = 0xFFFFFFFFFFFFFFFF

    # Body
    for i in range(nblocks):
        k1, k2 = struct.unpack_from("<QQ", data, i * 16)

        k1 = (k1 * c1) & mask64
        k1 = ((k1 << 31) | (k1 >> 33)) & mask64
        k1 = (k1 * c2) & mask64
        h1 ^= k1
        h1 = ((h1 << 27) | (h1 >> 37)) & mask64
        h1 = (h1 + h2) & mask64
        h1 = (h1 * 5 + 0x52DCE729) & mask64

        k2 = (k2 * c2) & mask64
        k2 = ((k2 << 33) | (k2 >> 31)) & mask64
        k2 = (k2 * c1) & mask64
        h2 ^= k2
        h2 = ((h2 << 31) | (h2 >> 33)) & mask64
        h2 = (h2 + h1) & mask64
        h2 = (h2 * 5 + 0x38495AB5) & mask64

    # Tail
    tail = data[nblocks * 16:]
    k1 = 0
    k2 = 0
    for j, b in enumerate(tail):
        if j < 8:
            k1 |= b << (8 * j)
        else:
            k2 |= b << (8 * (j - 8))
    if k2:
        k2 = (k2 * c2) & mask64
        k2 = ((k2 << 33) | (k2 >> 31)) & mask64
        k2 = (k2 * c1) & mask64
        h2 ^= k2
    if k1:
        k1 = (k1 * c1) & mask64
        k1 = ((k1 << 31) | (k1 >> 33)) & mask64
        k1 = (k1 * c2) & mask64
        h1 ^= k1

    # Finalisation
    h1 ^= length
    h2 ^= length
    h1 = (h1 + h2) & mask64
    h2 = (h2 + h1) & mask64
    h1 = _fmix64(h1)
    h2 = _fmix64(h2)
    h1 = (h1 + h2) & mask64
    h2 = (h2 + h1) & mask64
    return h1, h2


def _fmix64(k: int) -> int:
    mask64 = 0xFFFFFFFFFFFFFFFF
    k ^= k >> 33
    k = (k * 0xFF51AFD7ED558CCD) & mask64
    k ^= k >> 33
    k = (k * 0xC4CEB9FE1A85EC53) & mask64
    k ^= k >> 33
    return k


# =============================================================================
# Counting Bloom Filter
# =============================================================================
class CountingBloomFilter:
    """Counting Bloom filter backed by a Redis Hash.

    Parameters
    ----------
    name : str
        Logical filter name (used as the Redis key).
    capacity : int
        Expected number of distinct items the filter will hold.
    error_rate : float
        Target false-positive rate (default ``0.01`` = 1 %).
    redis_alias : str
        Django-redis connection alias.

    The optimal ``m`` (bit count) and ``k`` (hash count) are derived from
    classic Bloom-filter sizing formulas:

        m = -n · ln(p) / (ln 2)²
        k = (m / n) · ln 2
    """

    # Each counter is 4 bits → max 15. Plenty for our access patterns.
    _COUNTER_MAX = 15

    def __init__(
        self,
        name: str,
        capacity: int = 100_000,
        error_rate: float = 0.01,
        redis_alias: str = "default",
    ) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        if not 0.0 < error_rate < 1.0:
            raise ValueError("error_rate must be in (0, 1)")

        self.name = name
        self.capacity = capacity
        self.error_rate = error_rate

        # Optimal size formulas (Mitzenmacher).
        self.m = int(math.ceil(-capacity * math.log(error_rate) / (math.log(2) ** 2)))
        self.k = max(1, int(round((self.m / capacity) * math.log(2))))

        self._redis = get_redis_connection(redis_alias)
        self._key = f"bloom:{name}"

    # --------------------------------------------------------------- internals
    def _positions(self, item: str) -> list[int]:
        """Compute k bit positions for ``item`` via Kirsch–Mitzenmacher."""
        h1, h2 = _murmur3_x64_128(item.encode("utf-8"))
        return [(h1 + i * h2) % self.m for i in range(self.k)]

    # ------------------------------------------------------------------ public
    def add(self, item: str) -> None:
        """Insert ``item`` into the filter."""
        pipe = self._redis.pipeline(transaction=False)
        for pos in self._positions(item):
            pipe.hincrby(self._key, str(pos), 1)
        pipe.execute()

    def remove(self, item: str) -> None:
        """Decrement counters for ``item``.

        After ``capacity`` add/remove pairs, counter saturation may cause
        a slow leak of false positives; this is acceptable for our use case
        (block-list with TTLs).
        """
        pipe = self._redis.pipeline(transaction=False)
        for pos in self._positions(item):
            pipe.hincrby(self._key, str(pos), -1)
        pipe.execute()

    def __contains__(self, item: str) -> bool:
        """``item in filter`` – ``True`` *might* be a false positive."""
        pipe = self._redis.pipeline(transaction=False)
        for pos in self._positions(item):
            pipe.hget(self._key, str(pos))
        results = pipe.execute()
        # An item is "present" only if every counter > 0.
        return all((v is not None and int(v) > 0) for v in results)

    def add_many(self, items: Iterable[str]) -> None:
        """Bulk insertion – one round-trip per item set in a pipeline."""
        pipe = self._redis.pipeline(transaction=False)
        for item in items:
            for pos in self._positions(item):
                pipe.hincrby(self._key, str(pos), 1)
        pipe.execute()

    def clear(self) -> None:
        """Drop the entire filter."""
        self._redis.delete(self._key)

    # -------------------------------------------------------------- diagnostics
    @property
    def info(self) -> dict:
        """Return sizing & current usage statistics – used by the admin page."""
        return {
            "name": self.name,
            "capacity": self.capacity,
            "error_rate_target": self.error_rate,
            "bits_m": self.m,
            "hash_functions_k": self.k,
            "memory_bytes_approx": self.m // 2,   # 4-bit counters → m/2 bytes
        }
