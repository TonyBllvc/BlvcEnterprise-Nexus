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

Stage 2 remediation verification:

```powershell
docker compose -f compose.yaml build nexus-api nexus-worker nexus-web
docker compose -f compose.yaml run --rm --no-deps nexus-api alembic -c /app/alembic.ini upgrade head
docker compose -f compose.yaml up -d nexus-api nexus-worker nexus-web
docker compose -f compose.yaml exec -T nexus-api pytest -q
docker compose -f compose.yaml exec -T nexus-api ruff check src tests
docker compose -f compose.yaml exec -T nexus-api alembic current
curl.exe -sS http://127.0.0.1:18000/health/live
curl.exe -sS http://127.0.0.1:18000/health/ready/database
curl.exe -sS -o NUL -w "%{http_code}\n" http://127.0.0.1:18080/vision/data
```

Verified result: Alembic `20261210_0003 (head)`, 76 backend tests passed, frontend tests/lint/typecheck/build passed, API and web smoke returned healthy/HTTP 200.

All published host ports are bound to `127.0.0.1`. Never use broad Docker prune or old-project resource names.
