# Actual API reference — implementation-maintained

Status: Stage 1 endpoints implemented and smoke-verified.

## Stage 1 endpoints

| Method | Path | Purpose | Verification |
|---|---|---|---|
| GET | `/health/live` | Process liveness only | HTTP 200 `{"status":"alive"}` |
| GET | `/health/ready/database` | PostgreSQL readiness | HTTP 200 ready; HTTP 503 unavailable |
| GET | `/health/ready/redis` | Redis availability | HTTP 200 available; HTTP 503 unavailable |
| GET | `/health/ready` | Overall API readiness | HTTP 200 with PostgreSQL ready; HTTP 503 for database outage |
| GET | `/api/v1/platform/souls` | Five-soul registry | Exactly five manifests verified |
| GET | `/api/v1/platform/notification-audio` | Disabled-by-default audio settings | Eight event settings, all disabled |

OpenAPI is available at `/docs` and `/redoc` only through the local stack configuration.

## Stage 2 BLVCVision endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/v1/vision/imports` | Submit base64 JSON/CSV content for immutable raw receipt, parsing, quality and quarantine preview |
| GET | `/api/v1/vision/imports/{dataset_id}` | Read receipt state, hash, byte length, quality and quarantine |
| POST | `/api/v1/vision/apply` | Apply a staged dataset canonically using `X-Nexus-Operator-Secret` and explicit `APPLY_CANONICAL` confirmation |
| GET | `/api/v1/vision/competitions` | Paginated canonical competition reads |
| GET | `/api/v1/vision/seasons` | Paginated canonical season reads |
| GET | `/api/v1/vision/teams` | Paginated canonical team reads |
| GET | `/api/v1/vision/fixtures` | Paginated canonical fixture reads, optionally filtered by season external ID |

Preview/import and canonical apply are separate operations. Apply is denied before any transaction unless a backend-configured operator secret is present and matches the request header with constant-time comparison.
