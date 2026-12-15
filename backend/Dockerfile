# ============================================================
# EISHERT BOT — Backend Dockerfile (FastAPI + uvicorn)
# Build context: ./backend
# ============================================================
FROM python:3.11-slim AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

# System deps required by psycopg2, cryptography, PyMuPDF
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies first (layer cache)
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy application code
COPY . .

# Create runtime dirs (uploads, logs)
RUN mkdir -p /app/uploads/pdfs /app/logs

# Run as non-root user
RUN useradd --create-home --shell /bin/bash eishert \
    && chown -R eishert:eishert /app
USER eishert

EXPOSE 8000

# Start API server. The scheduler runs inside the app process (APScheduler).
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
