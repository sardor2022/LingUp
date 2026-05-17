FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# OS dependencies. wget is used by health checks, curl by debugging.
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        libpq-dev \
        curl \
        wget \
        procps \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --upgrade pip wheel setuptools

COPY ./requirements.txt .
RUN pip install -r requirements.txt && \
    pip install "gunicorn" "uvicorn[standard]"

COPY . /app

COPY entrypoints.sh /entrypoints.sh
RUN chmod +x /entrypoints.sh

EXPOSE 8000

# Default entrypoint (overridden by docker-compose for celery / beat)
ENTRYPOINT ["/entrypoints.sh"]
