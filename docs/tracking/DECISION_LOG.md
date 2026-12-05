# Architecture and product decision log

Record approved decisions only. New proposals remain in the open-questions list until the owner approves them.

| ID | Decision | Status | Notes |
|---|---|---|---|
| D-001 | New separate product named BlvcEnterprise Nexus v2.2 | Approved | Must not modify old BlvcEnterprise |
| D-002 | Descriptor: Intelligence & Decision Platform | Approved | Master product positioning |
| D-003 | BLVCVision is active basketball product; CourtVision is its engine | Approved | Basketball only |
| D-004 | Five souls: Trader, Vision, Scope football, Soul 04, Soul 05 | Approved | Only Vision active now |
| D-005 | FastAPI backend | Approved | Domain engine independent of HTTP framework |
| D-006 | PostgreSQL + SQLAlchemy + Alembic | Approved direction | Strict DB integrity and transaction policy |
| D-007 | Celery + Redis background work | Approved | Durable job state in PostgreSQL |
| D-008 | React/Vite/TypeScript/Tailwind only styling | Approved | No Axios |
| D-009 | Redux Toolkit + RTK Query | Approved | No Zustand/TanStack Query overlap |
| D-010 | Native Fetch API | Approved | Central typed API client/integration |
| D-011 | Custom BLVC UI/Charts/Motion | Approved | No full UI framework, Recharts or Motion package by default |
| D-012 | Ollama CPU-only in Docker initially | Approved direction | No host driver/CUDA changes; benchmark small models |
| D-013 | Theme inheritance platform → soul → saved overrides | Approved direction | Live preview and settings UI |
| D-014 | Five soul-specific theme/asset slots | Approved | Defaults inherit global palette |
| D-015 | Sound notifications local and off by default | Approved | Per-event settings and original WAV prototype assets |
| D-016 | Durable work/checkpoints and restart resumption | Approved | Do not duplicate uncertain external/live actions |
| D-017 | Agent docs are documentation-first; actual docs updated after successful code | Approved | No false completion claims |
| D-018 | Local-first, commercialization-aware, no paid services initially | Approved | Future hosting/billing deferred |

## Open verification items (not product-direction questions)

- Resolve exact dependency versions at Stage 0 using official compatibility sources and lockfiles.
- Verify Docker/WSL environment and port availability without touching old app.
- Verify Ollama CPU-only container and selected model memory/quality on the actual system.
- Verify browser audio behaviour and user-interaction unlock for sound playback.
- Select free data sources only after coverage, licensing and rate-limit review.
