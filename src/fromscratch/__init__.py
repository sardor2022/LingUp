"""
From-scratch system-design components (Requirement R11)
========================================================

This package contains two production-grade primitives implemented from scratch,
each inspired by chapters of Martin Kleppmann's *Designing Data-Intensive
Applications* and Alex Xu's *System Design Interview*:

1. ``token_bucket`` – a distributed token-bucket rate limiter that uses a
   single, atomic Redis Lua script for race-free concurrent access. Drives
   the abuse-prevention middleware that protects every POST endpoint of the
   LingUp API.

2. ``bloom_filter`` – a counting-Bloom-filter blocklist for abusive IPs and
   compromised credentials. Implements the Mitzenmacher / Broder construction
   over MurmurHash3 hashes, with a Redis-backed bitset so multiple replicas
   share one filter.

Both components are unit-tested (see ``tests/``) and integrated into the
``src.apps.users.middleware`` request pipeline.
"""

from src.fromscratch.bloom_filter import CountingBloomFilter
from src.fromscratch.token_bucket import TokenBucketRateLimiter

__all__ = ["TokenBucketRateLimiter", "CountingBloomFilter"]
