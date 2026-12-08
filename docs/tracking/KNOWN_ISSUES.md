# Known issues and risks

| ID | Issue / risk | Current handling | Status |
|---|---|---|---|
| K-001 | Quadro P1000 driver is 555.99; do not upgrade for initial LLM | Ollama CPU-only in Docker; no GPU passthrough | Accepted constraint |
| K-002 | 16 GB RAM limits simultaneous heavy training and local LLM use | Resource limits, queues, one small LLM at a time, defer heavy jobs | Planned control |
| K-003 | Free basketball data coverage may be incomplete or restricted | Start manual/hybrid; review terms/coverage before provider integration | Open research task |
| K-004 | Market-history data may be insufficient for full historical betting backtests | Record limitations; collect timestamped odds prospectively | Known limitation |
| K-005 | Local shutdown can interrupt running jobs | PostgreSQL durable jobs, checkpoints and restart reconciliation | Planned requirement |
| K-006 | Starlette test client emits a FastAPI/HTTPX deprecation warning | Test suite passes; dependency update is deferred to dependency review | Low |
| K-007 | CSV import contract is limited to the initial flattened historical-fixture fields | JSON supports full approved contract examples; future richer CSV expansion requires contract review | Stage 2 limitation |
| K-008 | Player-game-stat import is not yet exposed by the initial contract | Typed canonical table exists; player-stat ingestion is deferred until the approved richer contract is supplied | Stage 2 limitation |

Add new issues with severity, reproduction, affected version/stage, workaround, owner and verified resolution evidence.
