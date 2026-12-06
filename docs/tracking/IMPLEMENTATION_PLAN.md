# Stage 1 Implementation Plan — BlvcEnterprise Nexus v2.2

## 1. Repository inspection findings

The repository is an isolated documentation baseline, not application code.

- Root package: README and `PACKAGE_MANIFEST.json`.
- Application area: `apps/web/public/brand/*` contains only `.gitkeep` brand directories.
- Existing source: no backend files, frontend source, dependency manifests, lockfiles, Dockerfiles, Compose files, migration tree or test configuration.
- Docker: no Compose or container configuration exists.
- Environment examples: none found.
- Assets: original notification WAV files are present under `assets/notification-sounds/`.
- Existing implementation to reuse: documentation and asset structure only. No application code can be reused.
- Documentation folders and implementation/tracking structures exist, but Stage 1 report and handover directories do not exist and must be created if implementation is authorized.

No Git or environment change was made during this planning session.

## 1A. Revision response

This revision incorporates the four accepted corrections:

1. The native plan remains at `C:\Users\Dell\.copilot\session-state\59386373-5e22-4156-8fec-c0e6f9fb291d\plan.md`, and a complete temporary review copy is saved to `docs/tracking/IMPLEMENTATION_PLAN.md`.
2. Health semantics are separated into process liveness, database readiness, Redis availability and overall API readiness.
3. Stage 1 defines the initial notification/audio settings foundation while deferring provider-specific research and any future sound behavior beyond the existing assets.
4. Documentation and tracking are the first implementation batch and precede application code or container startup.
5. Every future stage begins in a completely new VS Code AI agent chat session; the new agent may not rely on prior chat memory or prior native-plan location.
6. Every new stage plan is copied completely into `docs/tracking/IMPLEMENTATION_PLAN.md`, replacing that file rather than appending to it.

## 1B. Permanent stage-session workflow

Every development stage, including Stage 1 when implementation is authorized, must begin in a completely new VS Code AI agent chat session.

The new session must:

- Not depend on previous conversation memory or native-plan location.
- Read `README.md`, `docs/06_AGENTS.md`, `docs/tracking/CURRENT_STAGE.md`, `docs/tracking/BUILD_TRACKER.md`, the latest completed stage handover and relevant specifications/decision records.
- Read the current stage requirements and inspect the actual repository.
- Create and manage its own native `plan.md` in the new session's normal location.
- Replicate the complete current plan into `docs/tracking/IMPLEMENTATION_PLAN.md`.
- Confirm synchronization between the native plan and the repository copy before presenting the plan for review.

`docs/tracking/IMPLEMENTATION_PLAN.md` has exactly one purpose: temporary review copy of the current stage plan.

- A new stage session replaces its contents completely.
- It must never append old stage plans.
- It must never become a permanent implementation-plan archive.
- Completed stage reports and handovers remain historical records and are not deleted during plan replacement.
- The native VS Code session plan is never moved, renamed or replaced by the repository copy.

## 2. Documentation review

Files read and used:

- `README.md`
- `docs/01_PRD.md`
- `docs/02_DESIGN.md`
- `docs/03_ARCHITECTURE.md`
- `docs/04_DATABASE.md`
- `docs/05_API.md`
- `docs/06_AGENTS.md`
- `docs/07_README.md`
- `docs/08_PROJECT_IMPLEMENTATION.md`
- `docs/09_SETUP.md`
- `docs/10_FEATURE_DEVELOPMENT.md`
- `docs/11_AUTHENTICATION_SECURITY.md`
- `docs/14_TESTING_QA.md`
- `docs/implementation/DEPENDENCY_REGISTER.md`
- `docs/implementation/BACKEND_MODULE_MAP.md`
- `docs/implementation/FRONTEND_MODULE_MAP.md`
- `docs/implementation/API_REFERENCE.md`
- `docs/implementation/DATABASE_REFERENCE.md`
- `docs/implementation/VERIFIED_RUNBOOK.md`
- `docs/operations/DEPLOYMENT_AND_DOCKER.md`
- `docs/operations/RESOURCE_MANAGEMENT.md`
- `docs/operations/SOUL_REGISTRY_AND_EXTENSION_CONTRACT.md`
- `docs/tracking/CURRENT_STAGE.md`
- `docs/tracking/BUILD_TRACKER.md`
- `docs/tracking/DECISION_LOG.md`
- `docs/tracking/KNOWN_ISSUES.md`
- `docs/tracking/CHANGELOG.md`
- `docs/tracking/STAGE_0_REPORT_2026-12-05.md`

Missing:

- No application manifests, source, Docker files or lockfiles.
- No `docs/tracking/stage-reports/` directory or Stage 1 report.
- No `docs/tracking/handovers/` directory or Stage 1 handover.

Conflict and consequence:

- The owner-authorized planning input states that Stage 0 is accepted, while the local Stage 0 report and tracking currently say `Pending` or `Ready for owner acceptance`.
- Practical consequence: implementation must not proceed until local tracking is updated to the owner-accepted state. This is a documentation conflict, not an architectural disagreement.
- Resolution: treat the owner's explicit acceptance as authoritative. At the authorized implementation start, update `STAGE_0_REPORT_2026-12-05.md`, `CURRENT_STAGE.md`, `BUILD_TRACKER.md`, and `CHANGELOG.md` to say Stage 0 accepted and Stage 1 active. Do not change approved architecture.

No direct conflict was found between the PRD, architecture, setup, API, database or soul-registry specifications.

## 3. Stage 0 acceptance treatment

Stage 0 should be represented as:

- Accepted planning baseline.
- Stage 1 authorized.
- Package lockfiles and final image digests deferred to setup execution, not falsely treated as already installed.
- TypeScript 7 candidate requires a setup/build matrix test; it is not approved by merely being published.

No Stage 0 implementation evidence was found. Tracking updates are documentation-only and must record actual implementation later, not planning as completion.

## 4. Research findings

Checked 2026-12-06 against official package/image metadata.

### Python and backend candidates

| Dependency/image | Exact candidate | Official source | Support and compatibility | Recommendation |
|---|---|---|---|---|
| Python image | `python:3.14-slim` | [Docker Hub Python tags](https://hub.docker.com/v2/namespaces/library/repositories/python/tags/3.14-slim); [Python 3.14 docs](https://docs.python.org/3.14/) | Official linux/amd64 manifest exists. Python 3.14.10 is the current 3.14 documentation line. The checked amd64 manifest digest is `sha256:080b4f1282edb604b21e61dfca35d1d215ed6cd1c17de27ccfc34e6fadc4ee49`. | Suitable; pin an exact 3.14.x tag and digest after setup verification rather than relying on a floating tag. |
| FastAPI | `0.165.2` | [PyPI FastAPI](https://pypi.org/project/fastapi/) | Metadata identifies Python 3.14 support and Pydantic v2 compatibility. Stable. | Suitable candidate; retain exact pin in lock. |
| Pydantic | `2.14.4` | [PyPI Pydantic](https://pypi.org/project/pydantic/) | Stable metadata supports Python 3.14. | Suitable candidate; pin exact version. |
| SQLAlchemy | `2.1.10` | [PyPI SQLAlchemy](https://pypi.org/project/sqlalchemy/) | Stable metadata supports Python 3.14. | Suitable candidate; use async or sync only where justified. |
| Alembic | `1.20.1` | [PyPI Alembic](https://pypi.org/project/alembic/) | Stable metadata supports Python 3.14 and SQLAlchemy 2.x. | Suitable candidate; separate migration runner recommended. |
| Psycopg | `3.3.9`, extras `binary,pool` | [PyPI Psycopg](https://pypi.org/project/psycopg/) | Stable metadata supports Python >=3.10 and 3.14. Official docs require the extras explicitly. | Suitable; pin extras and pooled package through lock. |
| Celery | `5.7.0` | [PyPI Celery](https://pypi.org/project/celery/) | Stable metadata supports Python 3.14. Redis extra must be resolved. | Suitable candidate; concurrency 1. |
| PostgreSQL | Proposed `postgres:18`, checked tag digest | [Docker Hub PostgreSQL 18](https://hub.docker.com/v2/namespaces/library/repositories/postgres/tags/18) | Official linux/amd64 manifest digest: `sha256:32f5fdbf4d27ebe0d4552313126a593400f40b21bff207e43617b2305838bce3`. Minor tag/digest: UNVERIFIED in the checked response. | Use 18.x family; resolve a minor tag and full digest during setup, then record it. |
| Redis | Proposed `redis:8`, checked tag digest | [Docker Hub Redis 8](https://hub.docker.com/v2/namespaces/library/repositories/redis/tags/8) | Official linux/amd64 manifest digest: `sha256:fb203e9d513a16f6ac069fe15b907afefd760ce513aaf7371171d148be0ebc82`. Minor tag/digest: UNVERIFIED in the checked response. | Use 8.x family; resolve a minor tag and full digest during setup. |

### JavaScript and frontend candidates

| Dependency | Candidate from official npm metadata | Official source | Compatibility and constraint |
|---|---|---|---|
| React | `19.3.1` | [npm react](https://registry.npmjs.org/react/latest) | React stable; package engine is broad and compatible with host Node 26.13.1. |
| React DOM | Must be pinned to the exact same release as React | [npm react-dom](https://registry.npmjs.org/react-dom/latest) | Require React and React DOM to share one exact version. |
| Vite | `8.4.1` | [npm vite](https://registry.npmjs.org/vite/latest) | Node engine `^20.19.0 || >=22.12.0`, compatible with Node 26.13.1. Requires ecosystem plugin compatibility testing. |
| TypeScript | Candidate `7.0.2`; conservative `6.x` fallback | [npm typescript](https://registry.npmjs.org/typescript/latest) | 7.0.2 is now the npm latest and Node engine metadata is >=16.20.0, but major-version ecosystem churn means it must not be pinned before a Vite/React/plugin matrix build check. Recommend 6.x until setup matrix passes; record the exact result. |
| Tailwind CSS | `4.3.5` | [npm tailwindcss](https://registry.npmjs.org/tailwindcss/latest) | Stable; peer with paired Vite plugin. |
| Tailwind Vite plugin | `4.3.5` | [npm @tailwindcss/vite](https://registry.npmjs.org/@tailwindcss%2fvite/latest) | Declare a peer-compatible Vite 8 range. |
| Redux Toolkit | `2.16.0` | [npm @reduxjs/toolkit](https://registry.npmjs.org/@reduxjs%2ftoolkit/latest) | RTK Query is included; React 19-compatible package metadata should be matrix-verified. |
| TanStack Router | Stage 0 `1.170.46`, latest checked `1.171.0` | [npm @tanstack/react-router](https://registry.npmjs.org/@tanstack%2freact-router/latest) | Node >=20.19; React/DOM peer >=18 or >=19. Prefer no unreviewed advance beyond Stage 0: exact setup selection should be `1.171.0` only if release compatibility is confirmed, otherwise retain `1.170.46` plus lock. |
| React Hook Form | Stage 0 `7.92.0`, latest checked `7.93.0` | [npm react-hook-form](https://registry.npmjs.org/react-hook-form/latest) | Supports React 16.8+; setup matrix confirms React 19 compatibility. Prefer exact setup-tested 7.93.0 or 7.92.0 conservatively. |
| Zod | `4.6.7` | [npm zod](https://registry.npmjs.org/zod/latest) | Zod v4; suitable for frontend boundary validation. |
| Lucide React | `1.88.0` | [npm lucide-react](https://registry.npmjs.org/lucide-react/latest) | React peer supports 19; exact package is a setup candidate, not preapproved. |

Revisions from Stage 0 registry candidates to later latest values are technical updates, not owner approvals. Final pins belong in setup work only after a compatibility matrix/build passes.

### Lockfiles and reproducibility

- Python: use a project `pyproject.toml` and an application lock (`uv.lock` is the preferred low-complexity option) with exact direct and transitive resolutions. If the team uses no existing lock convention, select uv in setup only because it supports the approved container and has not yet been official-matrix-verified.
- Alternative conservative Python approach: pin direct dependencies and use `pip-tools`/`requirements*.txt`; do not invent a lock until setup. The plan should not lock in uv unless setup verification passes.
- JavaScript: `package.json` plus `package-lock.json` from npm 11.20.0. Use exact pins or exact lock resolution; do not rely on ranges for reproduced builds.
- Docker: pin minor tags and immutable `sha256` digests in Compose or image build arguments. Record linux/amd64 and applicable manifest details.
- Update policy: review direct/transitive security and compatibility changes in a controlled batch, never during feature work.

## 5. Proposed architecture

### Isolation

- Compose project: `blvcenterprise-nexus`.
- Dedicated services: `nexus-web`, `nexus-api`, `nexus-postgres`, `nexus-redis`, `nexus-worker-maintenance`, optional `nexus-worker-ingestion`, `nexus-beat`.
- Prefer Compose-generated names over fixed `container_name`; if fixed names are required, use a unique `blvcnexus-*` prefix.
- Unique Nexus networks and volumes, for example `nexus_internal`, `nexus_postgres_data`, `nexus_redis_data`.
- Bind all development ports to `127.0.0.1`.
- Separate `.env` and `.env.example`; never reference old-project paths or volumes.
- Do not run Docker prune, volume prune or broad cleanup commands.
- Port conflicts: inspect `docker ps`, Compose project listings and host listeners read-only. Select ports only after conflict checks; never stop old containers.

Recommended initial Compose shape:

- `api`: FastAPI; no ML stack.
- `web`: Vite build/development service; one lightweight frontend container or host dev process.
- `postgres`: PostgreSQL 18.x.
- `redis`: Redis 8.x broker/cache.
- `worker-maintenance`: Celery concurrency 1 for future durable job skeleton; no prediction logic.
- `beat`: only include if Stage 1 actually requires scheduled work. For the minimum shell, omit Beat until a reviewed scheduled requirement exists.
- Optional ingestion/prediction worker profiles: defer workers with domain-specific queues unless Stage 1 acceptance explicitly requires queue availability. A single conservative worker is the smallest safe proof.

The Stage 0 report recommends separate worker responsibilities but Stage 1 should establish no unnecessary worker processes. Use one `worker` profile/concurrency 1 for queue smoke tests unless a separate queue responsibility is measurably required.

### Backend

Proposed structure:

```text
apps/api/
  pyproject.toml
  alembic.ini
  alembic/
    env.py
    versions/
  src/nexus/
    main.py
    core/
      config.py
      logging.py
      errors.py
      lifecycle.py
    infrastructure/
      db/
        engine.py
        session.py
        base.py
      redis/
      celery/
        app.py
        worker.py
    platform/
      souls/
        registry.py
        manifests/
      health/
      settings/
    souls/
      vision/
        __init__.py
  tests/
```

Keep FastAPI, Celery and SQLAlchemy outside domain modules. Use Pydantic for API contracts and SQLAlchemy models for persistence. Use UTC-aware timestamps and explicit `Session.begin()`/`AsyncSession.begin()` boundaries. Health endpoint semantics:

- `/health/live`: process liveness only. It proves that the API process can respond and must not query PostgreSQL or Redis.
- `/health/ready/database`: database readiness only. It performs a bounded SQLAlchemy connection/query check.
- `/health/ready/redis`: Redis availability only. It performs a bounded ping.
- `/health/ready`: overall API readiness. PostgreSQL is required because it is authoritative API/application persistence. Redis and the Celery worker are optional background-processing dependencies for the initial foundation.
- If Redis or Celery is unavailable, `/health/ready` remains healthy for API/database functionality when no queued work is required. It exposes Redis and worker status separately and may mark overall readiness degraded only if the approved API contract requires queue functionality for the current request.
- A process being alive never means the database is ready or that queued work can be served.
- Docker API health checks should use liveness for restart decisions and readiness for operational visibility; do not restart the API solely because Redis or an optional worker is stopped.
- `/api/v1/platform/souls`: read-only registry response for the shell.
- `/docs` and `/redoc`: enabled in local development; explicit local-only exposure.

Initial migration:

- Configure Alembic to create the schema through a dedicated migration job/command.
- Start with an empty baseline migration plus infrastructure/job registry tables only if accepted design evidence requires them.
- Do not put migrations in API startup.
- Roll forward and roll back only in disposable test databases during Stage 1.

### Frontend

Proposed structure:

```text
apps/web/
  package.json
  package-lock.json
  vite.config.ts
  tsconfig.json
  src/
    app/
      router.tsx
      store.ts
    platform/
      layout/
      souls/
      settings/
      shell/
    shared/
      api/
      components/
      hooks/
      state/
    theme/
      tokens.css
    souls/
      vision/
    tests/
  public/
    brand/
```

Use strict TypeScript. Configure Redux Toolkit and RTK Query. RTK Query may only own typed server-state slices; platform UI state stays in Redux where it is genuinely shared. Use native Fetch through the RTK Query base API. Use TanStack Router for shell routes. Build a platform shell, soul switcher, five-soul registry, loading/error/empty states, and responsive sidebar/mobile navigation. Theme tokens are centralized in Tailwind v4 CSS and custom property declarations.

No Axios, Sass, CSS Modules, styled-components, Recharts or Motion/Framer Motion. No full third-party UI framework.

### Notification and audio foundation

Stage 1 establishes the initial settings and asset foundation only; it does not implement a complete notification engine or notification event catalogue.

- Keep the existing original WAV assets at `assets/notification-sounds/`.
- Add a platform settings schema/register for per-event sound selection and volume.
- Default all sound playback to disabled.
- Register known event category and sound selection values in a typed frontend/backend contract without inventing unrelated notification behavior.
- Copy or serve only the existing local assets; do not download external audio or add remote audio dependencies.
- Add a disabled-by-default audio preference path and browser test plan for user-gesture unlock behavior.
- Defer provider/operational event generation, quiet hours and advanced notification orchestration to the stage that implements notification workflows.

This is sufficient for the Stage 1 shell and avoids silently omitting the approved notification requirements while keeping domain notification behavior out of initial application code.

## 6. Implementation batches

### Batch 1 — Documentation-first tracking and review copy

Objective: record owner acceptance, activate Stage 1, create required tracking directories and prove Nexus is distinguishable before implementation.

Prerequisites: owner authorization; no Docker mutations yet.

Files: `docs/tracking/STAGE_0_REPORT_2026-12-05.md`, `docs/tracking/CURRENT_STAGE.md`, `docs/tracking/BUILD_TRACKER.md`, `docs/tracking/CHANGELOG.md`, `docs/tracking/KNOWN_ISSUES.md`, `docs/tracking/stage-reports/`, `docs/tracking/handovers/`, `docs/tracking/IMPLEMENTATION_PLAN.md`, `docs/06_AGENTS.md`, tracking guidance sections in `docs/07_README.md` or `docs/08_PROJECT_IMPLEMENTATION.md` as appropriate.

Approach:

- Record Stage 0 as accepted and Stage 1 as active without claiming application implementation is complete.
- Create the Stage report and handover directories.
- Add the workflow rule that the native VS Code plan remains the working plan and `docs/tracking/IMPLEMENTATION_PLAN.md` is its complete temporary Nexus review copy.
- Replace, do not append to, the temporary copy whenever a stage plan is revised.
- Record that every future stage must begin in a new VS Code agent session that re-reads the project handover/specifications and creates a new native plan.
- At Stage 1 closure, retain the report and handover but remove the temporary implementation-plan file or replace it with no implementation plan? The approved cleanup rule for the next stage: after a stage is completed, verified and closed, the temporary file is deleted or left empty/with a clear "No active implementation plan" marker until the next plan replaces it; it must never become an old-plan archive.
- Add Compose project identity, service names, networks, volumes and `.env` boundaries only after documentation is consistent.
- Perform read-only port/listener preflight.

Tests: tracking consistency review, document link/path review, Compose config validation, network/volume name inspection and old-project resource comparison.

Acceptance:

- `blvcenterprise-nexus` project name is explicit.
- Stage 0 is recorded accepted and Stage 1 active.
- `docs/tracking/stage-reports/` and `docs/tracking/handovers/` exist.
- `docs/tracking/IMPLEMENTATION_PLAN.md` exactly matches the complete native plan at this review point.
- Agent/tracking documents explain the native-plan and temporary-copy workflow.
- No application or container implementation is represented as complete.
- No old container/volume/network/source reference exists.
- Published ports are localhost-bound and conflict-checked.

### Batch 2 — Backend runtime and configuration

Prerequisites: Batch 1.

Files: backend pyproject/container files, `src/nexus/main.py`, config/logging/error/lifecycle modules.

Approach: add Python 3.14 image, FastAPI app factory, Pydantic settings validation, structured JSON logging, stable error envelope and process live endpoint.

Tests: configuration tests, app startup tests, HTTPX contract tests.

Acceptance:

- Clean app startup.
- Invalid environment fails fast with safe names, never secret values.
- Live health endpoint does not imply dependency readiness.

### Batch 3 — Database and migration foundation

Prerequisites: Batch 2; isolated PostgreSQL service.

Files: engine/session modules, Alembic environment/migration runner, migration baseline, test database configuration.

Approach: add SQLAlchemy lifecycle and Alembic separate from API startup. Add one disposable baseline migration.

Tests: migration upgrade/downgrade or forward repair in disposable DB, session rollback test, PostgreSQL constraint smoke test.

Acceptance:

- API cannot use old database or volume.
- Migration can reach a known revision and connect.
- Readiness reports database status accurately.

### Batch 4 — Redis/Celery foundation

Prerequisites: Batches 2-3.

Files: Celery app/worker entrypoints, queue configuration, a simple infrastructure-only smoke task, worker Docker entrypoint.

Approach: one Celery worker, concurrency 1, broker Redis; PostgreSQL remains source of job truth. Add a queue smoke test with no domain logic.

Tests: Redis ping, worker registration, task round trip, retry/idempotency skeleton test.

Acceptance:

- Worker starts and processes a minimal task.
- Redis outage is visible but not fatal to database/API-only health.
- No ML packages or domain logic exist in the worker image.

### Batch 5 — Frontend shell

Prerequisites: Batch 2 API contracts; independent of database batch for static shell once base API shape exists.

Files: Vite/TypeScript/Tailwind package and source tree.

Approach: create strict app bootstrap, router, Redux store, RTK Query base API, shell layout, theme tokens and responsive navigation. Add the initial disabled-by-default notification/audio settings foundation and register the existing local WAV assets, but do not add notification event logic.

Tests: Vitest/Testing Library component tests, strict typecheck, lint and production build.

Acceptance:

- Frontend starts cleanly.
- It calls the live and readiness endpoints through typed RTK Query or a native Fetch wrapper.
- Loading, error and empty states are visible and accessible.
- Sound settings default to disabled and no external audio dependency or asset is introduced.

### Batch 6 — Five-soul registry

Prerequisites: Batches 2 and 5.

Files: backend registry manifest modules; frontend soul switcher and route placeholders.

Approach: register all five souls, mark BLVCVision active/CourtVision engine, mark others Coming Soon/reserved, and prevent navigation to placeholder soul business routes.

Tests: backend registry unit test and frontend registry/shell interaction test.

Acceptance:

- Exactly five entries.
- No football/BLVCTrader/Soul 04/Soul 05 implementation is introduced.
- BLVCVision and CourtVision are identifiable.

### Batch 7 — Health, smoke tests and documentation

Prerequisites: all prior batches.

Files: Compose health checks, test configuration, `VERIFIED_RUNBOOK.md`, implementation maps, dependency register, stage report and handover.

Approach: run smallest integration smoke proving web/API/postgres/Redis/worker communication. Update docs only with verified evidence.

Tests: Docker config; backend unit/integration; frontend unit/build/type/lint; migration; smoke.

Acceptance: owner-readable evidence and no false completion claims.

## 7. Testing strategy

Backend:

- pytest unit/API tests.
- HTTPX/TestClient.
- PostgreSQL integration for rollback and constraints.
- Redis ping and Celery task round trip.
- Alembic upgrade test against disposable database.
- Ruff and static typing; Pyright or an approved equivalent may be selected during setup.

Frontend:

- Vitest.
- React Testing Library.
- strict `tsc --noEmit`.
- ESLint.
- production Vite build.
- optional Playwright only after shell routes are stable; do not make it a Stage 1 dependency unless browser smoke is needed.

Docker:

- `docker compose config`.
- read-only conflict inspection.
- health/liveness/readiness distinction.
- prove API liveness while PostgreSQL is stopped and distinguish the API as live but database not ready.
- prove Redis outage leaves core API/database readiness green or explicitly degraded according to the endpoint contract, while Redis availability endpoint reports unavailable.
- prove overall API readiness does not report dead for an unavailable optional worker if core API/database requests remain functional.
- start/stop/restart smoke.
- isolated-network DNS/connectivity checks.

Every test command, counts and outcomes will be recorded in the Stage 1 report. Skipped checks will remain explicitly skipped.

## 8. Documentation plan

During implementation update:

- `docs/tracking/CURRENT_STAGE.md`
- `docs/tracking/BUILD_TRACKER.md`
- `docs/tracking/DECISION_LOG.md` only for approved decisions
- `docs/tracking/CHANGELOG.md`
- `docs/tracking/KNOWN_ISSUES.md`
- `docs/tracking/CAPABILITY_REGISTER.md`
- `docs/08_PROJECT_IMPLEMENTATION.md`
- `docs/implementation/DEPENDENCY_REGISTER.md`
- `docs/implementation/BACKEND_MODULE_MAP.md`
- `docs/implementation/FRONTEND_MODULE_MAP.md`
- `docs/implementation/API_REFERENCE.md`
- `docs/implementation/DATABASE_REFERENCE.md`
- `docs/implementation/VERIFIED_RUNBOOK.md`
- `docs/operations/DEPLOYMENT_AND_DOCKER.md`
- `docs/operations/RESOURCE_MANAGEMENT.md`

Create:

- `docs/tracking/stage-reports/STAGE_1_REPORT_YYYY-MM-DD.md`
- `docs/tracking/handovers/STAGE_1_HANDOVER.md`

The report will include objective, implementation summary, file inventory, runtime behavior, API/frontend/database/Docker changes, dependency sources, exact commands/results, security/integrity/resource analysis, known issues, deviations and next action.

The handover will be self-contained and include identity, five souls, current stage, accepted decisions, files, tests, failures, unresolved work, acceptance status and next authorized task.

Agent workflow documentation must also state:

- The native VS Code `plan.md` is the agent's working implementation plan.
- `docs/tracking/IMPLEMENTATION_PLAN.md` is a temporary, complete convenience copy for owner/ChatGPT review.
- Every plan revision updates both copies exactly.
- The temporary file contains only the current stage plan, never append-only history.
- After Stage 1 is accepted and closed, remove or neutralize the temporary file rather than preserving it as an archive.
- The next stage plan replaces the temporary file with the complete next plan.
- Every stage begins in a new VS Code AI agent chat session.
- The new session must inspect repository documentation and the latest handover itself and must not rely on prior-session memory.

## 9. Risks and mitigations

- Accidental old-resource reuse: unique project/networks/volumes/DB credentials, explicit no-mount policy and read-only preflight.
- Resource pressure: one worker, concurrency 1, no Beat unless required, no ML stack, no Ollama.
- Dependency churn: exact pins and lockfiles after setup matrix; TypeScript 7 not default.
- Docker tag drift: minor tags and immutable amd64 digests recorded.
- Secret leakage: `.env.example` placeholders only, no real secrets in docs or logs.
- Migration risk: no startup migration and disposable database tests.
- Scope creep: no prediction, ingestion, betting, ML or other-soul logic.
- Readiness confusion: separate liveness and readiness semantics.
- Documentation false claims: implementation maps/report only updated after evidence.

## 10. Unresolved questions

No genuine owner decision is required to start the proposed foundation.

Potential verification items, not blocker questions:

- Final exact minor PostgreSQL/Redis tags and Docker digests remain UNVERIFIED until setup has registry access.
- Final TypeScript major remains setup-matrix-dependent.
- Beat inclusion should remain omitted until a scheduled Stage 1 requirement is accepted.
- Pyproject lock mechanism should use uv or pip-tools only after setup compatibility/clean-install testing.

## Recommended implementation sequence

1. Batch 1: isolation/tracking.
2. Batch 2: backend runtime.
3. Batch 3: PostgreSQL/Alembic.
4. Batch 4: Redis/Celery.
5. Batch 5: frontend shell.
6. Batch 6: soul registry.
7. Batch 7: integration smoke and documentation.

Frontend Batch 5 can begin after the API contract shell exists and may run independently of database/migration work, but the final integration batch remains sequential.

## Plan readiness

The Stage 1 plan is ready for technical review. It is not implementation authorization and no repository or environment changes have been made.
