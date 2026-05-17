"""
Django settings for the LingUp project.

Restructured for the Group Project Specification (Spring 2026):

* polyglot persistence (Postgres + Redis + MinIO)        – R5
* unified observability (django-prometheus + OTel + logs) – R12
* Celery beat schedule for the daily-settlement pipeline  – R10
* hardened security headers in production
"""

import os
from datetime import timedelta
from pathlib import Path
from typing import List, Tuple

from decouple import config

BASE_DIR = Path(__file__).resolve().parent.parent

# -----------------------------------------------------------------------------
# Core
# -----------------------------------------------------------------------------
SECRET_KEY = config("SECRET_KEY")
DEBUG = config("DEBUG", cast=bool, default=False)
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "jazzmin",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # 1st-party
    "src.apps.users",
    "src.apps.contact",
    "src.apps.course",
    "src.apps.category",
    "src.apps.lesson",
    "src.apps.theme",
    "src.apps.price",
    "src.apps.notification",
    "src.apps.chat",
    "src.apps.webinar",
    "src.apps.logs",
    "src.apps.payment",
    "src.apps.observability",   # R12

    # 3rd-party
    "rest_framework",
    "drf_spectacular",
    "rest_framework_simplejwt",
    "rest_framework_simplejwt.token_blacklist",
    "corsheaders",
    "django_minio_backend",
    "django_prometheus",        # R12
]

MIDDLEWARE = [
    # Prometheus middleware MUST be first / last for correct timing.
    "django_prometheus.middleware.PrometheusBeforeMiddleware",

    "django.middleware.security.SecurityMiddleware",
    "src.apps.users.middleware.PostRateLimitMiddleware",   # token-bucket + bloom filter (R11)
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",

    "django_prometheus.middleware.PrometheusAfterMiddleware",
]

CORS_ALLOW_ALL_ORIGINS = True
ROOT_URLCONF = "src.core.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR, "src/apps/users/templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "src.core.wsgi.application"
ASGI_APPLICATION = "src.core.asgi.application"

# -----------------------------------------------------------------------------
# Relational DBMS (R3) – django-prometheus wraps the backend so query
# latency is exported automatically.
# -----------------------------------------------------------------------------
DATABASES = {
    "default": {
        "ENGINE": "django_prometheus.db.backends.postgresql",
        "NAME": config("DB_NAME"),
        "USER": config("DB_USER"),
        "PASSWORD": config("DB_PASSWORD"),
        "HOST": config("DB_HOST"),
        "PORT": config("DB_PORT"),
        "CONN_MAX_AGE": 60,
        "OPTIONS": {"connect_timeout": 5},
    }
}

# -----------------------------------------------------------------------------
# REST framework + OpenAPI (R4, R13)
# -----------------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "src.apps.users.authentication.SingleDeviceJWTAuthentication",
    ),
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(days=7),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=30),
    "BLACKLIST_AFTER_ROTATION": True,
    "ROTATE_REFRESH_TOKENS": True,
    "AUTH_TOKEN_CLASSES": ("rest_framework_simplejwt.tokens.AccessToken",),
    "TOKEN_BLACKLIST_ENABLED": True,
}

SPECTACULAR_SETTINGS = {
    "TITLE": "LingUp Project API",
    "DESCRIPTION": (
        "Public REST API of the LingUp learning platform. "
        "Built for the Spring 2026 Database Application & Design group project."
    ),
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SWAGGER_UI_SETTINGS": {"persistAuthorization": True},
    "SECURITY": [{"BearerAuth": []}],
    "COMPONENTS": {
        "securitySchemes": {
            "BearerAuth": {
                "type": "http",
                "scheme": "bearer",
                "bearerFormat": "JWT",
            }
        }
    },
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# -----------------------------------------------------------------------------
# i18n / tz
# -----------------------------------------------------------------------------
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Tashkent"
USE_I18N = True
USE_TZ = True

# -----------------------------------------------------------------------------
# Static / media
# -----------------------------------------------------------------------------
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"] if (BASE_DIR / "static").exists() else []
STATIC_ROOT = os.path.join(BASE_DIR, "staticfiles")

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
AUTH_USER_MODEL = "users.Users"

# -----------------------------------------------------------------------------
# Celery (R10 – batch pipeline) – Redis as both broker and backend.
# -----------------------------------------------------------------------------
CELERY_BROKER_URL = config("CELERY_BROKER_URL", default="redis://redis:6379/0")
CELERY_RESULT_BACKEND = config("CELERY_RESULT_BACKEND", default="redis://redis:6379/0")
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE
CELERY_TASK_ALWAYS_EAGER = config("CELERY_TASK_ALWAYS_EAGER", cast=bool, default=False)

# Periodic schedule – the daily settlement pipeline + housekeeping jobs.
CELERY_BEAT_SCHEDULE = {
    "settle-daily-payments": {
        "task": "src.apps.payment.tasks.settle_daily_payments",
        "schedule": 60 * 60 * 24,        # every 24 h
    },
    "expire-stale-rate-limit-blocks": {
        "task": "src.apps.users.task.expire_stale_blocks",
        "schedule": 60 * 60,             # hourly
    },
    "compute-category-ratings": {
        "task": "src.apps.category.tasks.recompute_category_ratings",
        "schedule": 60 * 30,             # every 30 min
    },
}

# -----------------------------------------------------------------------------
# Object storage (MinIO – R5)
# -----------------------------------------------------------------------------
MINIO_ENDPOINT = config("MINIO_ENDPOINT")
MINIO_ACCESS_KEY = config("MINIO_ACCESS_KEY")
MINIO_SECRET_KEY = config("MINIO_SECRET_KEY")
MINIO_USE_HTTPS = config("MINIO_USE_HTTPS", cast=bool, default=False)

MINIO_EXTERNAL_ENDPOINT = config("MINIO_EXTERNAL_ENDPOINT")
MINIO_EXTERNAL_ENDPOINT_USE_HTTPS = config(
    "MINIO_EXTERNAL_ENDPOINT_USE_HTTPS", cast=bool, default=False
)
MINIO_PRIVATE_BUCKETS: List[str] = []
MINIO_PUBLIC_BUCKETS = [config("BUCKET")]
MINIO_POLICY_HOOKS: List[Tuple[str, dict]] = []
MINIO_URL_EXPIRY_HOURS = timedelta(days=1)
MINIO_MEDIA_FILES_BUCKET = config("MINIO_MEDIA_FILES_BUCKET")
MEDIA_URL = f"http://{MINIO_ENDPOINT}/{MINIO_MEDIA_FILES_BUCKET}/"

# -----------------------------------------------------------------------------
# Redis cache (R5, R6) – also wrapped by django-prometheus for hit/miss metrics
# -----------------------------------------------------------------------------
CACHES = {
    "default": {
        "BACKEND": "django_prometheus.cache.backends.redis.RedisCache",
        "LOCATION": config("REDIS_CACHE_URL", default="redis://redis:6379/1"),
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
            "IGNORE_EXCEPTIONS": True,
            "socket_connect_timeout": 2,
            "socket_timeout": 2,
        },
        "KEY_PREFIX": "lingup",
    }
}

# -----------------------------------------------------------------------------
# Django Channels (R7 – WebSocket protocol)
# -----------------------------------------------------------------------------
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {"hosts": [("redis", 6379)]},
    },
}

# -----------------------------------------------------------------------------
# Logging (R12)
# -----------------------------------------------------------------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "{levelname} {asctime} {module} {process:d} {thread:d} {message}",
            "style": "{",
        },
        "json": {
            "format": (
                '{{"ts":"{asctime}","level":"{levelname}","logger":"{name}",'
                '"replica":"' + os.environ.get("REPLICA_ID", "unknown") + '",'
                '"msg":"{message}"}}'
            ),
            "style": "{",
        },
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "json"},
        "database": {
            "class": "src.apps.logs.log_handlers.DatabaseHandler",
            "formatter": "verbose",
            "level": "WARNING",
        },
    },
    "loggers": {
        "django": {"handlers": ["console", "database"], "level": "INFO", "propagate": True},
        "lingup": {"handlers": ["console", "database"], "level": "INFO", "propagate": False},
    },
    "root": {"handlers": ["console", "database"], "level": "WARNING"},
}

CSRF_TRUSTED_ORIGINS = [
    "https://api.lingup.uz",
    "http://127.0.0.1",
    "http://localhost",
]

# -----------------------------------------------------------------------------
# Security in production
# -----------------------------------------------------------------------------
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_BROWSER_XSS_FILTER = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    X_FRAME_OPTIONS = "DENY"
