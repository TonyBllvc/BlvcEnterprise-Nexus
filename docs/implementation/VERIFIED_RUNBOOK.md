# Verified runbook — implementation-maintained

Status: Stage 1 stack verified locally.

Compose project: `blvcenterprise-nexus`

Local URLs:

- API: `http://127.0.0.1:18000`
- Web: `http://127.0.0.1:18080`
- PostgreSQL: `127.0.0.1:15432`
- Redis: `127.0.0.1:16379`

Verified commands:

```powershell
docker compose -f compose.yaml config
docker compose build
docker compose up -d nexus-postgres nexus-redis
docker compose run --rm nexus-api alembic upgrade head
docker compose up -d nexus-api nexus-worker nexus-web
docker compose ps
docker compose exec nexus-api pytest -q
docker compose exec nexus-api ruff check src tests
docker compose exec nexus-api alembic current
```

All published host ports are bound to `127.0.0.1`. Never use broad Docker prune or old-project resource names.
