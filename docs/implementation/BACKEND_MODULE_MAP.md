# Backend module map — implementation-maintained

Status: implemented for Stage 1.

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
