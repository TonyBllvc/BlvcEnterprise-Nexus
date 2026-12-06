# Dependency register — implementation-maintained

Status: Stage 1 direct dependencies and locks resolved and installed for verification.

For each direct runtime/development dependency record: package, exact locked version, license, purpose, which container/package uses it, why custom implementation was not preferred, security/advisory review date and upgrade constraints. Distinguish direct from transitive dependencies. Avoid unnecessary packages and paid services. Link to `uv.lock`, `package-lock.json` and Docker image digests after created.

## Stage 0 compatibility candidates — 2026-12-05

These registry candidates are not installed and not locked. Final exact versions, licenses/advisory reviews and image digests must be recorded during setup.

| Package/image | Candidate stable version | Location | Status |
|---|---|---|---|
| Python image | `3.14-slim` | API, workers, migration runner | Candidate |
| FastAPI | `0.165.2` | Backend API image | Candidate |
| Pydantic | `2.14.4` | Backend API/worker | Candidate |
| SQLAlchemy | `2.1.10` | Backend API/worker | Candidate |
| Alembic | `1.20.1` | Migration runner/API image | Candidate |
| Psycopg | `3.3.9` with `binary,pool` extras | Backend API/worker | Candidate |
| Celery | `5.7.0` | Worker/beat image | Candidate |
| PostgreSQL image | `18` | PostgreSQL container | Candidate; pin minor/digest |
| Redis image | `8` | Redis container | Candidate; pin minor/digest |
| React | `19.3.1` | Frontend | Candidate |
| Vite | `8.4.1` | Frontend | Candidate; Node 22.12+ |
| TypeScript | `7.0.2` or conservative 6.x | Frontend | Requires setup matrix review |
| Tailwind CSS | `4.3.5` | Frontend | Candidate |
| Tailwind Vite plugin | `4.3.5` | Frontend | Pin together with Tailwind |
| Redux Toolkit | `2.16.0` | Frontend | Candidate |
| TanStack Router | `1.170.46` | Frontend | Candidate |
| React Hook Form | `7.92.0` | Frontend | Candidate |
| Zod | `4.6.7` | Frontend | Candidate registry result |

ML, Ollama, provider, optional analytics and commercial dependencies remain deferred until their implementation stages.

## Stage 1 verified direct versions

Python direct dependencies are recorded in `apps/api/requirements.txt`; exact transitive resolution is in `apps/api/requirements.lock.txt`. Verified direct packages include FastAPI 0.165.2, Pydantic 2.14.4, Pydantic Settings 2.12.0, SQLAlchemy 2.1.10, Alembic 1.20.1, Psycopg 3.3.9, Celery 5.7.0, Redis 7.1.0, Uvicorn 0.41.0, HTTPX 0.28.1, pytest 9.0.2 and Ruff 0.15.2.

JavaScript direct and transitive resolution is recorded in `apps/web/package.json` and `apps/web/package-lock.json`. Verified key packages include React 19.3.1, React DOM 19.3.1, React Redux 9.3.1, Redux Toolkit 2.16.0, TanStack Router 1.171.0, React Hook Form 7.93.0, Zod 4.6.7, Lucide React 1.88.0, Vite 8.4.1, TypeScript 6.0.3, Tailwind 4.3.5, Vitest 4.1.12 and typescript-eslint 8.74.0.

Docker images verified on 2026-12-06:

- `python:3.14-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604`
- `postgres:18@sha256:64c8b0d31e4ab6ea665e8426ea406a94bf52de3c05b3a4a8bf713704eefa9328`
- `redis:8@sha256:0bcd6f821eb9c2f05eb90b2442f3dde12785a76d006f57b1c524a2ced486ff96`
- `node:26-alpine@sha256:454d0b047f8c94058fee4e5c4c05c6ff84eb61989321c334cbb6f343f295a9eb`
- `nginx:1.29-alpine@sha256:5616878291a2eed594aee8db4dade5878cf7edcb475e59193904b198d9b830de`

Official source metadata: PyPI project pages, npm registry, Docker Hub official-image digest responses and package documentation. ML, Ollama and prediction dependencies remain deferred.
