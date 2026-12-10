# Backend module map — implementation-maintained

Status: implemented for Stage 1 and Stage 2 remediation.

Actual modules:

- `apps/api/src/nexus/main.py`: FastAPI application, liveness/readiness and platform endpoints.
- `apps/api/src/nexus/core/config.py`: environment settings and validated database/Redis URLs.
- `apps/api/src/nexus/core/logging.py`: structured JSON logging.
- `apps/api/src/nexus/core/errors.py`: stable validation error payload foundation.
- `apps/api/src/nexus/infrastructure/db/engine.py`: SQLAlchemy engine and transaction session scope.
- `apps/api/src/nexus/infrastructure/db/base.py`: declarative base.
- `apps/api/src/nexus/infrastructure/celery/app.py`: Celery application and infrastructure smoke task.
- `apps/api/src/nexus/platform/souls.py`: exact five-soul registry.
- `apps/api/src/nexus/platform/settings.py`: disabled-by-default notification/audio settings.
- `apps/api/alembic/`: migration environment and baseline migration.
- `apps/api/src/nexus/souls/vision/contracts.py`: strict JSON/CSV and player/period contracts.
- `apps/api/src/nexus/souls/vision/models.py`: canonical, import, reconciliation, operation and orphan persistence models.
- `apps/api/src/nexus/souls/vision/storage.py`: durable atomic raw storage and read-back verification.
- `apps/api/src/nexus/souls/vision/service.py`: per-record parsing, quarantine and orphan reconciliation.
- `apps/api/src/nexus/souls/vision/reconciliation.py`: source-aware identity resolution and operator decisions.
- `apps/api/src/nexus/souls/vision/apply.py`: atomic apply, replay, concurrency and failure recovery.
- `apps/api/src/nexus/souls/vision/api.py`: vision read/import/apply/reconciliation/recovery endpoints.
- `apps/api/alembic/versions/20261210_0003_stage2_remediation.py`: forward remediation migration.
