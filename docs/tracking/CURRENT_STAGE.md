# Current stage and session continuity

Last updated: 2026-12-03

## Current state

- Project: BlvcEnterprise Nexus v2.2.
- Planning package: generated for owner review.
- Application code: not started.
- Current stage: Stage 0 — documentation review and environment preflight.
- Active product: BLVCVision (basketball).
- Engine: CourtVision.
- Existing BlvcEnterprise: must remain untouched.

## Current decisions

- Master name: BlvcEnterprise Nexus.
- Descriptor: Intelligence & Decision Platform.
- Five souls: BLVCTrader, BLVCVision, BLVCScope, Soul 04, Soul 05.
- Backend: FastAPI; PostgreSQL; SQLAlchemy; Alembic; Celery + Redis.
- Frontend: React/Vite/TypeScript/Tailwind; Redux Toolkit + RTK Query; TanStack Router; React Hook Form + Zod; native Fetch.
- Custom: BLVC UI, BLVC Charts (no Recharts), BLVC Motion (no Motion/Framer Motion default).
- Local LLM candidate: Ollama CPU-only Docker service; optional to prediction pipeline.
- No host NVIDIA driver/CUDA changes.
- Initial Docker Python baseline: 3.14.x; host Python 3.15.2 remains unchanged.
- Host Node 26.13.1/npm 11.20.0 remain unchanged at preflight.

## Next action

Owner reviews this documentation package. After owner approval, perform Stage 0 preflight/setup planning step-by-step. Do not start Stage 1 until the setup checklist is accepted.

## Stage 0 close-out review

- 2026-12-05 close-out report: `docs/tracking/STAGE_0_REPORT_2026-12-05.md`
- Documentation, dependency registry review and resource assessment recorded.
- Package lockfiles and Docker setup remain deferred to accepted setup work.
- Stage 0 remains ready for owner acceptance; it is not marked complete.

## Handoff inputs for a new ChatGPT session

Attach/read: root README, `docs/06_AGENTS.md`, `docs/tracking/CURRENT_STAGE.md`, `docs/tracking/BUILD_TRACKER.md`, latest stage report, decision log and relevant specifications. Ask ChatGPT to summarize current state and identify the single next authorized action before proceeding.
