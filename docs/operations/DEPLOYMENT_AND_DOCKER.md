# Local deployment and Docker isolation

## Target

`C:\Users\Dell\Documents\Programmes\Personal\scheme-project\BlvcEnterprise-Nexus`

It must be a sibling of the existing `BlvcEnterprise` project, not a child of it.

## Compose identity

Use project name `blvcenterprise-nexus`. Prefer Compose-managed generated container names; avoid conflicting fixed `container_name` values. Use unique images, networks, volumes and environment files. Set configurable host ports after checking existing application ports.

## Planned services

Web, FastAPI API, PostgreSQL 18.x, Redis, Celery worker(s), scheduler and optional CPU-only Ollama. ML training dependencies may be installed in a separate worker image/profile so API image remains lean. Use explicit resource reservations/limits where supported and tested.

## Safety

Never run broad Docker prune commands. Never stop or remove existing old-app containers. Do not reuse existing volumes. Bind local development ports to localhost unless owner explicitly approves LAN exposure. Store persistent data in Nexus-specific volumes/bind mounts. Use health checks and dependency readiness rather than assuming startup order means readiness.

## Stage 1 verified isolation

- Project name: `blvcenterprise-nexus`
- Internal network: `blvcenterprise-nexus_internal`
- Volumes: `blvcenterprise-nexus_postgres_data`, `blvcenterprise-nexus_redis_data`
- Published ports: API `127.0.0.1:18000`, web `127.0.0.1:18080`, PostgreSQL `127.0.0.1:15432`, Redis `127.0.0.1:16379`
- No old-container, network or volume names were reused.

## Development/production separation

Provide development and production-oriented Compose configurations/overrides. Development may include hot reload and bind mounts. Production later uses immutable builds, non-root users, restricted ports, secrets, backups and health monitoring. Do not activate commercial cloud infrastructure now.
