# API and contract standards

## 1. API framework

FastAPI with Pydantic contracts. Keep business logic in application/domain services, not route functions. Version externally visible APIs (initial namespace `/api/v1`). Use response schemas and explicit error envelopes.

## 2. Contract ownership

Pydantic models define validated API and ingestion contracts. SQLAlchemy models define persistence. Generated OpenAPI is the API contract source for frontend type generation. Generate TypeScript types from OpenAPI (for example, openapi-typescript) and run contract/type checks when backend schemas change.

## 3. API conventions

- Consistent resource names and HTTP semantics.
- UUID identifiers for internal entities.
- UTC timestamps in ISO 8601; also retain source timezone when relevant.
- Explicit pagination, filtering, sorting and date/time ranges.
- Clear validation errors with field paths and stable error codes.
- Idempotency keys for retry-sensitive POST operations.
- Request/correlation IDs in logs and error responses.
- Explicit API timeouts and cancellation behaviour.
- Do not expose internal stack traces or secrets to clients.

## 4. Long-running operations

Research, imports, prediction batches, simulations, training and recovery tasks return durable job IDs. The API records the job request and state in PostgreSQL before dispatch. Provide status, progress, checkpoint, cancel/pause/retry/resume capabilities only where safe. Queue dispatch uses a transactional outbox or equivalent reliable pattern.

## 5. Initial endpoint families (illustrative, subject to contract design)

- `/api/v1/platform/health`, `/operations`, `/settings`, `/notifications`, `/souls`
- `/api/v1/vision/leagues`, `/seasons`, `/teams`, `/players`, `/fixtures`
- `/api/v1/vision/research-requests`, `/datasets`, `/imports`, `/corrections`
- `/api/v1/vision/predictions`, `/simulations`, `/markets`, `/odds`
- `/api/v1/vision/betting-decisions`, `/paper-tickets`, `/match-reviews`
- `/api/v1/vision/models`, `/evaluations`, `/training-runs`
- `/api/v1/jobs/{job_id}` and related operation endpoints

Do not implement every endpoint at initialization. Each stage owns its detailed API contract and acceptance tests.

## 6. Data import contracts

Support a versioned envelope for AI research and historical CSV/JSON data. Include dataset ID, schema version, dataset type, source type, created time, data-as-of time, sources, records and data-quality report. Reject unsupported schema versions. Preserve raw submissions. Validate structure, then business rules, then identity/duplicate/conflict rules before canonical application.

## 7. Error classes

Use stable machine-readable codes such as `VALIDATION_FAILED`, `DATA_CONFLICT`, `DATA_STALE`, `SOURCE_UNAVAILABLE`, `JOB_INTERRUPTED`, `MODEL_UNAVAILABLE`, `MODEL_DEGRADED`, `INTEGRITY_VIOLATION`, `SAFE_MODE_ACTIVE`, `RISK_BLOCKED` and `APPROVAL_REQUIRED`. Codes must be documented and tested before use.
