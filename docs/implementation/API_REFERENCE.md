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
