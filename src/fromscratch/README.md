# From-scratch system-design components

This directory satisfies **Requirement R11** of the Group Project
Specification: *"Re-implement from scratch at least one component
described in Martin Kleppmann's Designing Data-Intensive Applications
or Alex Xu's System Design Interview… The component must be integrated
into your running system."*

We implemented **two** complementary primitives because the second one
makes the first one cheap to operate at scale:

| File                | What it is                              | DDIA / SDI reference                                 |
| ------------------- | --------------------------------------- | ---------------------------------------------------- |
| `token_bucket.py`   | Distributed token-bucket rate limiter   | Alex Xu, *System Design Interview* vol. I, ch. 4     |
| `bloom_filter.py`   | Counting Bloom filter with MurmurHash3  | Kleppmann, *DDIA* ch. 3, pp. 78–83                   |

Both are written in pure Python, depend only on `redis-py`/`django_redis`,
and are unit-tested in `tests/test_fromscratch.py`.

---

## 1. Token-bucket rate limiter

### Why we chose token bucket

| Algorithm        | Burst friendly | Memory per key | Concurrency-safe in Redis |
| ---------------- | -------------- | -------------- | ------------------------- |
| Fixed window     | ❌             | O(1)           | yes                       |
| Sliding window   | ❌             | O(window)      | yes, but expensive        |
| Leaky bucket     | ❌             | O(1)           | yes                       |
| **Token bucket** | **✅**         | **O(1)**       | **yes** (Lua script)      |

A token-bucket allows short bursts (good for legitimate users who hit
several endpoints quickly) while still capping the long-term rate. It
needs only two scalars per key (`tokens`, `last_refill_ts`), which is
exactly what we keep in a Redis Hash.

### Race conditions we solved

A naïve implementation looks like:

```python
tokens = cache.get(key)
if tokens > 0:
    cache.set(key, tokens - 1)
    allow()
```

This is a **classic TOCTOU race**: two replicas can each read `tokens=1`
at the same time, both decide "allow", and the user gets 2× the rate.
We avoid this by running the *entire* read-refill-decrement-write cycle
inside a single Redis Lua script. Redis evaluates Lua scripts atomically
under its single-threaded execution model, so the operation is
linearisable across the whole cluster of `web1`, `web2`, and the Celery
worker.

### Integration

* `src/apps/users/middleware.py` instantiates two limiters — one strict
  bucket for write methods (POST/PUT/PATCH/DELETE) and one generous
  bucket for read methods.
* The limiter is consulted **after** the Bloom filter pre-check
  (see § 2 below).
* On denial we emit a `429` with `Retry-After` and
  `X-RateLimit-Remaining` headers, per the IETF draft
  `draft-ietf-httpapi-ratelimit-headers`.

### Trade-offs

* **Failure mode is fail-open.** If Redis is unreachable we return
  *allowed* — the Nginx-level burst limit (`limit_req_zone`) still
  provides defence in depth.
* **Time skew between Compose hosts** could cause double-refill once
  per restart; in practice all containers share the host clock.
* **Memory bound.** The TTL is set to `2 × capacity / refill_rate` so
  idle buckets are reclaimed automatically.

---

## 2. Counting Bloom filter

### Why a Bloom filter

LingUp's abuse-prevention path needs to reject **already-blocked IPs**
before they touch any expensive resource. A naïve approach (`SET`
membership in Redis or a `WHERE ip = …` against Postgres) costs at
least one network round-trip per request. A Bloom filter answers
"definitely not in the set" in O(1) probes with no false negatives,
and accepts a small (~1 %) false-positive rate.

### Sizing

Given an expected capacity of 100 000 distinct IPs and a target
false-positive rate of 1 %:

```
m = -n · ln(p) / (ln 2)²  ≈  958 506 bits  ≈  120 KB
k = (m/n) · ln 2          ≈  7 hash functions
```

### Counting variant

A plain Bloom filter can only insert items. We need **removal** so
that an IP whose token bucket has refilled can be forgiven. Each cell
therefore stores a 4-bit counter (max 15), and `remove()` decrements
the counters set by `add()`. This is the classic Mitzenmacher /
Broder construction.

### Hashing

We need *k* independent hash functions per probe. Instead of running
*k* separate hashes we use **Kirsch–Mitzenmacher double hashing**:

```
h_i(x) = (h1(x) + i · h2(x)) mod m   for i = 0..k-1
```

where `h1` and `h2` are the two 64-bit halves returned by
**MurmurHash3-x64-128**, which we implemented in pure Python at the
top of `bloom_filter.py`. The Kirsch–Mitzenmacher paper proves this
gives the same false-positive rate as *k* independent hashes for our
parameter range, while needing only one hash evaluation per check.

### Trade-offs

* **Counter saturation.** With 4-bit counters, an item hashed > 15
  times sticks at 15 and remove no longer decrements it back to 0 —
  manifesting as a slow leak of false positives. For our use case
  (block-list with TTL-based eviction) this is acceptable.
* **No enumeration.** The hourly housekeeping task (`expire_stale_blocks`)
  walks recent log entries to collect candidate IPs instead of
  iterating the filter.
* **Redis Hash field count.** A 1 M-cell filter uses 1 M hash fields,
  which is well within Redis's design limits but should be split into
  multiple shards if we ever exceed 100 M items.

---

## How to run the tests

```bash
docker compose exec web1 python manage.py test src.fromscratch
```

The tests use `fakeredis` so they run without a live Redis instance.

## Files

```
src/fromscratch/
├── __init__.py        # public API: TokenBucketRateLimiter, CountingBloomFilter
├── token_bucket.py    # Lua-backed atomic token bucket
├── bloom_filter.py    # counting Bloom filter + MurmurHash3
├── README.md          # this file
└── tests/
    ├── __init__.py
    ├── test_token_bucket.py
    └── test_bloom_filter.py
```
