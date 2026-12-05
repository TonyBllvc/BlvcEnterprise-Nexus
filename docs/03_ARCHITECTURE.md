# System architecture

## 1. Architectural choice

Use a **modular monolith with independently running workers**. This provides strong module boundaries without premature microservices. FastAPI is the API framework. The domain and analytical engines must not depend on FastAPI so they can be invoked by API routes, Celery tasks, tests and future adapters.

## 2. Logical layers

1. **Presentation:** React/Vite/TypeScript/Tailwind operator application.
2. **API/application layer:** FastAPI routers, request/response contracts, auth, orchestration and service interfaces.
3. **Domain layer:** platform and soul-owned business rules; independent of transport and persistence.
4. **Intelligence layer:** data ingestion, normalization, feature engineering, statistics, models, simulations, betting analysis and learning.
5. **Infrastructure layer:** SQLAlchemy/PostgreSQL, Redis/Celery, filesystem/object-like local storage, LLM provider, external provider adapters, observability.

Use dependency inversion and adapter interfaces at external boundaries. Do not let domain modules import API routers or concrete provider clients.

## 3. Platform and souls

The platform owns identity/access, soul registry, shared configuration, themes, notification preferences, audio preferences, audit, operational monitoring, job registry, storage abstractions, help/manual and shared integration contracts.

Five soul registrations:
- BLVCTrader — stock exchange trading; Coming Soon.
- BLVCVision — basketball; active build focus.
- BLVCScope — future football product; Coming Soon.
- Soul 04 — reserved.
- Soul 05 — reserved.

Each soul owns its domain logic, API namespace, data ownership, configuration namespace, tests and extension manifest. Shared services must not contain soul-specific business logic. Cross-soul interaction requires explicit contracts/events.

## 4. BLVCVision/CourtVision subsystems

Data sources/adapters → intake/staging → validation and reconciliation → canonical basketball data → time-aware feature engineering → statistical/ML/neural models → calibrated ensemble → market/value/risk evaluation → forecast and decision records → outcome reconciliation → model evaluation and controlled learning.

Research prompting, local LLM support, bookmaker intelligence, post-match tracking, live state and model governance are separate modules with defined contracts.

## 5. Runtime processes

- `web`: React application, built/served locally.
- `api`: FastAPI application.
- `postgres`: authoritative persistent data store.
- `redis`: broker/cache/coordination; not the permanent source of workflow truth.
- Celery workers with separate queues for ingestion, prediction/simulation, evaluation/training and maintenance.
- scheduler/beat process for configured periodic tasks.
- optional `ollama` service, local CPU-only initially, isolated from the prediction-critical path.

The exact Compose service names and ports are implementation details recorded after a verified setup. All container/project/volume/network names must be distinct from the old application.

## 6. Resilience principles

- Independent components and bounded failure domains.
- Graceful degradation for non-critical provider/model failure.
- Fail closed for critical data integrity, security, settlement and execution risks.
- Durable database job records and checkpoints.
- Idempotent retryable work.
- Transactional outbox for database-to-queue event publication.
- Health checks, structured logs, metrics, traces and incident records.
- Controlled recovery; no autonomous production source-code editing.

## 7. Database and transactions

PostgreSQL is authoritative. SQLAlchemy 2.x/2.1 typed ORM and explicit transaction contexts provide transaction boundaries. Pydantic contracts are separate from database models. Use migrations, constraints, foreign keys, unique indexes, check constraints, row locking where needed and idempotency keys. See `operations/DATA_INTEGRITY_AND_TRANSACTIONS.md`.

## 8. Local AI

Generative AI is an optional provider interface. Ollama in a CPU-only Docker service is the initial candidate. llama.cpp may be added later through the same interface. A model may help research, explain, summarize and diagnose, but cannot authoritatively calculate betting probabilities or bypass validation/authorization. The prediction pipeline must work when the LLM is stopped or unavailable.

## 9. Technology direction

Backend: Python 3.14 container baseline (host Python 3.15.2 remains untouched), FastAPI, Pydantic, SQLAlchemy, Alembic, Psycopg, PostgreSQL, Celery and Redis.

Frontend: existing host Node 26.13.1/npm 11.20.0 accepted for initial compatibility testing; React, Vite, TypeScript, Tailwind v4, Redux Toolkit/RTK Query, TanStack Router, React Hook Form and Zod. Use native Fetch. Lucide and owner-provided/custom SVG only.

Analytics: NumPy, Pandas, SciPy, scikit-learn, XGBoost, PyTorch and MLflow; add Optuna, CatBoost, LightGBM, PyArrow, Statsmodels or SHAP when their stages require them.

Do not blindly pin a version from an old conversation. At Stage 0, verify compatible stable releases from official sources, resolve dependencies, run install/build/test checks and commit lockfiles. No unreviewed major upgrades.

## 10. Future commercial readiness

Keep clear boundaries for future tenants, organizations, entitlements, billing, public web/SEO, hosted deployment and provider credentials. Do not implement these commercial features in the local first release unless separately approved.
