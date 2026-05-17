# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [1.0.0] — 2026-05-17

The first stable release of LingUp, submitted as our group project for the
Database Application and Design course.

### Added
* **R3 — Relational layer.** PostgreSQL 16 in Compose with named volume,
  Django migrations and idempotent `seed_data` management command.
* **R4 — REST API.** ~60 endpoints across users, courses, lessons,
  categories, themes, payments, contact, webinar, notifications and
  chat. Interactive OpenAPI 3 documentation served at `/`.
* **R5 — Polyglot persistence.**
  * Redis 7 as cache and pub/sub channel layer.
  * MinIO as the S3-compatible object store for user-uploaded
    receipts, profile pictures and webinar covers.
* **R6 — Performance.** `django-redis` cache with key prefix and LRU
  eviction; selected indexes on `Users.email`, `Course.title`,
  `Lesson.theme_id`, `Chat.users` (M2M through-table). Cache vs cold
  query results documented in §7 of the design report.
* **R7 — WebSockets.** Two Django Channels consumers: `chat/<id>/` and
  `notifications/`. Token authentication is handled by the custom
  `JWTAuthMiddleware`.
* **R8 — API gateway.** Nginx 1.27 in front of two Django replicas
  (`web1`, `web2`) using `least_conn` load balancing. Gzip, WebSocket
  upgrade, and an in-gateway burst-rate limit are configured in
  `nginx/conf.d/default.conf`.
* **R9 — docker-compose.** Single-file orchestration of 12 services,
  every stateful service uses a named volume and a health-check, and
  only the gateway port is exposed.
* **R10 — Batch pipeline.** Celery worker + Beat with three scheduled
  jobs (daily settlement, hourly block-list expiry, half-hourly
  category-rating recompute). Each workflow is documented with a BPMN
  diagram in `docs/bpmn/`.
* **R11 — From-scratch component.** `src/fromscratch/token_bucket.py`
  implements a distributed token-bucket rate limiter via an atomic
  Redis Lua script. `src/fromscratch/bloom_filter.py` adds a counting
  Bloom filter (Mitzenmacher / Kirsch–Mitzenmacher hashing over
  MurmurHash3-x64-128). Both are integrated into
  `src/apps/users/middleware.py` and serve every request.
* **R12 — Observability.** `django-prometheus` exposes `/metrics`;
  OpenTelemetry SDK instruments Django, Postgres, Redis and Celery
  with OTLP-gRPC export to Tempo; logs are shipped to Loki via
  Promtail-compatible JSON formatting; Grafana provisions one default
  dashboard correlating traces, logs and metrics for any user action.
* **R13 — Documentation.** A 12-page design report
  (`docs/report.pdf`), live Swagger UI, this README, and per-file
  in-line docstrings.

### Security
* Argon2 password hashing.
* JWT access (7 d) + rotating refresh (30 d) with blacklist on rotation.
* Rate-limit headers (`Retry-After`, `X-RateLimit-Remaining`) on every
  response.
* `SECURE_PROXY_SSL_HEADER`, secure cookies and HSTS-ready settings
  in production builds.

### Known limitations
* Outbound e-mail (welcome / confirmation) is fire-and-forget; no
  bounce handling.
* The Bloom-filter blocklist cannot be enumerated; the hourly
  housekeeping task walks recent log entries instead.
* WebSocket sticky sessions are not used: Channels relies on the
  Redis layer to route messages, so a chat client may reconnect to
  a different replica without losing messages.

## [0.1.0] — 2026-04-22

Initial scaffold. Django + DRF skeleton with users, courses, lessons,
categories and themes.
