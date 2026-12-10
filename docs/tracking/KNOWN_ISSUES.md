# Known issues and risks

| ID | Issue / risk | Current handling | Status |
|---|---|---|---|
| K-001 | Quadro P1000 driver is 555.99; do not upgrade for initial LLM | Ollama CPU-only in Docker; no GPU passthrough | Accepted constraint |
| K-002 | 16 GB RAM limits simultaneous heavy training and local LLM use | Resource limits, queues, one small LLM at a time, defer heavy jobs | Planned control |
| K-003 | Free basketball data coverage may be incomplete or restricted | Start manual/hybrid; review terms/coverage before provider integration | Open research task |
| K-004 | Market-history data may be insufficient for full historical betting backtests | Record limitations; collect timestamped odds prospectively | Known limitation |
| K-005 | Local shutdown can interrupt running jobs | PostgreSQL durable jobs, checkpoints and restart reconciliation | Planned requirement |
| K-006 | Starlette test client emits a FastAPI/HTTPX deprecation warning | Test suite passes; dependency update is deferred to dependency review | Low |
| K-007 | CSV import remains limited to flattened fixture fields unless JSON columns provide richer structures | JSON columns support periods, team statistics, player statistics and source IDs; broader CSV schema expansion requires contract review | Stage 2 limitation |
| K-008 | Player-stat apply requires explicit available lineup evidence | Strict contract and database lineup FK reject unverified or unavailable membership | Resolved by Stage 2 remediation |

Add new issues with severity, reproduction, affected version/stage, workaround, owner and verified resolution evidence.
