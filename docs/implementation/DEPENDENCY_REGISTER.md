# Dependency register — implementation-maintained

Status: dependency versions not yet resolved or installed for Nexus.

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
