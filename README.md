# LingUp — Language Learning Platform

> **Course:** Database Application and Design (Spring 2026)
> **University:** Inha University in Tashkent
> **Project type:** Group project (4–6 students), 20 % of the final mark.

LingUp is a small but realistic full-stack distributed system that lets
language learners and tutors find each other, schedule paid lessons, chat
in real time, and watch live webinars. It is built around the thirteen
requirements (R1 – R13) of the official project specification.

[![CI](https://github.com/REPLACE_ME/LingUp-Project/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11-blue)
![Postgres](https://img.shields.io/badge/postgres-16-blue)
![Docker](https://img.shields.io/badge/docker-compose-blue)
![License](https://img.shields.io/badge/license-MIT-green)

---

## Table of contents
1. [Architecture](#architecture)
2. [Tech stack](#tech-stack)
3. [One-command bring-up](#one-command-bring-up)
4. [URL map](#url-map)
5. [Environment variables](#environment-variables)
6. [Repository layout](#repository-layout)
7. [Development workflow](#development-workflow)
8. [Testing](#testing)
9. [Observability dashboards](#observability-dashboards)
10. [Contribution guide](#contribution-guide)
11. [Changelog](#changelog)

---

## Architecture

```
                                     ┌─────────────────┐
                                     │  Browser / app  │
                                     └────────┬────────┘
                                              │  http(s)
                                  ┌───────────▼───────────┐
                                  │  Nginx API Gateway    │  ← R8
                                  │   (load-balancer)     │
                                  └───┬───────────────┬───┘
                                      │               │
                          ┌───────────▼────┐ ┌────────▼─────────┐
                          │  web1 (Django) │ │  web2 (Django)   │  ← R4, R8
                          └───┬─────┬──┬───┘ └──┬──────┬──┬─────┘
                              │     │  │        │      │  │
                ┌─────────────▼┐  ┌─▼──▼─┐   ┌──▼──┐ ┌─▼──▼──┐ ┌──────────┐
                │   Postgres   │  │Redis │   │MinIO│ │Celery │ │Beat (R10)│
                │     (R3)     │  │ (R5) │   │(R5) │ │  (R10)│ │          │
                └──────────────┘  └──────┘   └─────┘ └───────┘ └──────────┘

   Observability (R12):  Prometheus  ──┐
                         Loki         ─┼─►  Grafana ──► dashboards
                         Tempo (OTLP) ─┘
```

The full system diagram, the hand-designed ER diagram, the
docker-compose dependency graph and the BPMN workflows live in `docs/`
and in the design report (`docs/report.pdf`).

## Tech stack

| Layer                  | Choice                       | Why                                              |
| ---------------------- | ---------------------------- | ------------------------------------------------ |
| Web framework          | **Django 5 + DRF**           | Mature ORM, admin out of the box, big ecosystem  |
| API style #1 (R4)      | **REST + OpenAPI 3**         | Standard for CRUD; auto-documented via Swagger   |
| API style #2 (R7)      | **WebSockets**               | Real-time chat & notifications                   |
| Relational store (R3)  | **PostgreSQL 16**            | ACID, JSONB, GIN full-text, mature replication   |
| Cache / pub-sub (R5)   | **Redis 7**                  | < 1 ms ops, doubles as Channels & Celery broker  |
| Object store (R5)      | **MinIO**                    | S3-compatible, easy to self-host                 |
| Async tasks (R10)      | **Celery + Beat**            | Periodic jobs and out-of-band side effects       |
| Gateway / LB (R8)      | **Nginx 1.27**               | Battle-tested HTTP/1.1 + WS reverse proxy        |
| Metrics (R12)          | **Prometheus + django-prometheus** | Pull-based, label-rich                     |
| Logs (R12)             | **Loki**                     | Cheap, label-indexed log store                   |
| Traces (R12)           | **OpenTelemetry → Tempo**    | Vendor-neutral OTLP exporter                     |
| Dashboards (R12)       | **Grafana 11**               | One UI for traces, logs and metrics              |
| From-scratch (R11)     | **Token-bucket + Bloom**     | DDIA primitives implemented in `src/fromscratch` |

## One-command bring-up

```bash
git clone https://github.com/REPLACE_ME/LingUp-Project.git
cd LingUp-Project
cp .env.example .env       # adjust passwords if you wish
docker compose up -d --build
```

That's all. Compose will:

1. Pull / build every image.
2. Wait for Postgres, Redis and MinIO health-checks to go green.
3. Run database migrations and load demo data via the
   `seed_data` management command (idempotent).
4. Bring up two Django replicas (`web1`, `web2`) behind Nginx.
5. Start Celery worker + Beat scheduler.
6. Boot Prometheus, Loki, Tempo and Grafana.

Then open:

| URL                            | What you'll see                                |
| ------------------------------ | ---------------------------------------------- |
| http://localhost               | Swagger UI – the REST API documentation        |
| http://localhost/api/schema/redoc/ | ReDoc rendering of the same OpenAPI schema |
| http://localhost/admin/        | Django admin (login with `DJANGO_SUPERUSER_*`) |
| http://localhost:3000          | Grafana (anonymous viewer + `admin / admin`)   |
| http://localhost:9001          | MinIO console (`MINIO_ACCESS_KEY`)             |

To tear the stack down (and wipe data):

```bash
docker compose down -v
```

## URL map

The REST API is mounted under `/api/`. The full endpoint table with
verbs, payload schemas and example responses is auto-generated by
`drf-spectacular`. Visit `/` for the interactive Swagger UI or
`/api/schema/` to download `openapi.json`.

| Group              | Prefix            | Highlights                                  |
| ------------------ | ----------------- | ------------------------------------------- |
| Auth & users       | `/api/auth/`      | Register, JWT login, email confirm, profile |
| Catalogue          | `/api/category/`, `/api/course/`, `/api/lesson/`, `/api/theme/` | CRUD + filtering    |
| Pricing            | `/api/price-list/`, `/api/skills/`     | Localised pricing                            |
| Chat (WS, R7)      | `ws://.../ws/chat/<chat_id>/?token=…`  | Real-time messaging                          |
| Notifications (WS) | `ws://.../ws/notifications/?token=…`   | Live system pushes                           |
| Webinars           | `/api/webinar/`                        | Live-lecture scheduling                      |
| Payments           | `/api/payments/`, `/api/confirmations/`| Manual card payments + receipt confirmation  |
| Contacts           | `/api/contact/`, `/api/contact-via-telegram/` | Inbound lead capture                  |
| Health / metrics   | `/healthz`, `/readyz`, `/metrics`      | Used by Compose, Prometheus and the gateway  |

## Environment variables

| Variable                           | Required | Default                | Notes                                  |
| ---------------------------------- | -------- | ---------------------- | -------------------------------------- |
| `SECRET_KEY`                       | yes      | —                      | Django secret                          |
| `DEBUG`                            | no       | `False`                | Never `True` in production             |
| `DB_NAME` / `DB_USER` / `DB_PASSWORD` / `DB_HOST` / `DB_PORT` | yes | — | Postgres connection                  |
| `REDIS_CACHE_URL`                  | no       | `redis://redis:6379/1` | Cache and channels backend             |
| `CELERY_BROKER_URL`                | no       | `redis://redis:6379/0` | Celery message broker                  |
| `MINIO_ENDPOINT` / `MINIO_EXTERNAL_ENDPOINT` | yes | —                  | Internal vs external MinIO host        |
| `MINIO_ACCESS_KEY` / `MINIO_SECRET_KEY` | yes | —                       | MinIO root creds                       |
| `BUCKET` / `MINIO_MEDIA_FILES_BUCKET` | yes | `lingup`               | Public bucket created on first run     |
| `GRAFANA_PASSWORD`                 | no       | `admin`                | Grafana admin password                 |
| `OTEL_EXPORTER_OTLP_ENDPOINT`      | no       | `http://tempo:4317`    | OpenTelemetry trace exporter           |
| `DJANGO_SUPERUSER_EMAIL` / `DJANGO_SUPERUSER_PASSWORD` | no | `admin@lingup.uz` / `ChangeMe123!` | Bootstrap superuser at first migration |

A complete annotated list lives in `.env.example`.

## Repository layout

```
LingUp-Project/
├── docker-compose.yml          # full stack orchestration  (R9)
├── Dockerfile                  # Python 3.11-slim image
├── entrypoints.sh              # migrations + seed + uvicorn boot
├── .env.example                # all environment variables documented
├── nginx/                      # API gateway   (R8)
│   ├── nginx.conf
│   └── conf.d/default.conf
├── observability/              # metrics / logs / traces  (R12)
│   ├── prometheus.yml
│   ├── loki-config.yaml
│   ├── tempo-config.yaml
│   └── grafana/
├── docs/                       # diagrams, BPMN, design report PDF
│   ├── er-diagram.svg
│   ├── system-architecture.svg
│   ├── compose-dependency-graph.svg
│   ├── bpmn/
│   │   ├── daily_settlement.svg
│   │   ├── email_confirmation.svg
│   │   └── rating_recompute.svg
│   └── report.pdf
├── src/
│   ├── core/                   # Django project (settings, urls, asgi, celery)
│   ├── api/                    # DRF routers, views, serializers
│   ├── apps/                   # Django apps (one per bounded context)
│   │   ├── users/  category/  course/  lesson/  theme/  price/
│   │   │   notification/  chat/  contact/  webinar/  payment/
│   │   │   logs/  observability/  common/
│   └── fromscratch/            # R11 components
│       ├── token_bucket.py
│       ├── bloom_filter.py
│       └── README.md
└── requirements.txt
```

## Development workflow

```bash
# 1. clone & install
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pre-commit install

# 2. run dependencies only (Postgres + Redis + MinIO)
docker compose up -d postgres redis minio

# 3. run Django directly (faster reload than Docker)
export $(cat .env | xargs)
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

A pre-commit hook runs `autoflake`, `autopep8` and `pyflakes` on every
commit. Configuration is in `.pre-commit-config.yaml`.

## Testing

```bash
docker compose exec web1 python manage.py test src
```

CI runs the same command on every pull request – see
`.github/workflows/ci.yml`. Continuous-deployment to the production
droplet is wired via `.github/workflows/cd.yml`.

## Observability dashboards

After bring-up:

* **Grafana → "LingUp – API Overview"** (auto-provisioned) shows the
  per-replica request rate, p95 latency, rate-limit denials, DB query
  latency, cache hit ratio and a live tail of `WARNING`+ logs from
  Loki.
* `/metrics` on each replica exposes raw Prometheus counters.
* Trace context is propagated from the gateway via `traceparent` /
  `tracestate` headers (see `nginx/conf.d/default.conf`).

Screenshots used in §11 of the design report were taken from this
dashboard during a one-minute load test (`hey -n 500 -c 20 http://…`).

## Contribution guide

* Branch from `main`, name your branch `feature/<short-topic>` or
  `fix/<short-topic>`.
* Commits **must** be small and use the conventional format
  `type(scope): subject` — e.g. `feat(chat): add typing indicator`.
* Push, open a PR, wait for CI green, request at least one review.
* `main` is protected: only merge via fast-forward squash.
* Tag releases with `vX.Y.Z` (SemVer); CD picks up the tag and
  deploys to the droplet automatically.

## Changelog

See [`CHANGELOG.md`](CHANGELOG.md) for the full history of releases.
The current release is **v1.0.0** (2026-05-17).

---

© 2026 LingUp Team — Inha University in Tashkent.
Released under the MIT licence (see `LICENSE`).
