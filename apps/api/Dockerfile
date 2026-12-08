FROM python:3.14-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

RUN addgroup --system nexus && adduser --system --ingroup nexus nexus

COPY apps/api/requirements.lock.txt ./requirements.lock.txt
RUN pip install --no-cache-dir -r requirements.lock.txt

COPY apps/api/alembic.ini ./alembic.ini
COPY apps/api/alembic ./alembic
COPY apps/api/src ./src
COPY apps/api/tests ./tests
COPY apps/api/pytest.ini ./pytest.ini
RUN mkdir -p /app/.pytest_cache /app/.ruff_cache && chown -R nexus:nexus /app
RUN mkdir -p /var/lib/nexus/raw-imports && chown -R nexus:nexus /var/lib/nexus

ENV PYTHONPATH=/app/src

USER nexus

EXPOSE 8000

CMD ["uvicorn", "nexus.main:app", "--host", "0.0.0.0", "--port", "8000"]
