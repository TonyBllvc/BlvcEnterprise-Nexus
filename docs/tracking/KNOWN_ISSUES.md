# Known issues and risks

| ID | Issue / risk | Current handling | Status |
|---|---|---|---|
| K-001 | Quadro P1000 driver is 555.99; do not upgrade for initial LLM | Ollama CPU-only in Docker; no GPU passthrough | Accepted constraint |
| K-002 | 16 GB RAM limits simultaneous heavy training and local LLM use | Resource limits, queues, one small LLM at a time, defer heavy jobs | Planned control |
| K-003 | Free basketball data coverage may be incomplete or restricted | Start manual/hybrid; review terms/coverage before provider integration | Open research task |
| K-004 | Market-history data may be insufficient for full historical betting backtests | Record limitations; collect timestamped odds prospectively | Known limitation |
| K-005 | Local shutdown can interrupt running jobs | PostgreSQL durable jobs, checkpoints and restart reconciliation | Planned requirement |
| K-006 | Starlette test client emits a FastAPI/HTTPX deprecation warning | Test suite passes; dependency update is deferred to dependency review | Low |

Add new issues with severity, reproduction, affected version/stage, workaround, owner and verified resolution evidence.
