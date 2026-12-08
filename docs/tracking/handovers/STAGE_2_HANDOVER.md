# Stage 2 Handover

## Completed stage

Stage 2 implements the BLVCVision basketball data core for strict JSON/CSV import, immutable raw receipts, quality/quarantine reporting, canonical browsing, reconciliation foundations and explicitly authorized canonical apply.

## Current status

- Stage 0: accepted.
- Stage 1: accepted.
- Stage 2: implemented and verified; external owner/ChatGPT acceptance pending.
- No provider adapters, odds, EV, predictions, betting or Stage 3 correction behavior was added.

## Approved decisions preserved

- FastAPI/Pydantic/SQLAlchemy/PostgreSQL/Alembic.
- React/Vite/TypeScript/Tailwind/Redux Toolkit/TanStack Router.
- Native Fetch and no Axios.
- Nexus-only Compose project, network and named volumes.
- PostgreSQL authoritative canonical storage.
- Raw bytes outside PostgreSQL in `nexus_raw_import_data`.
- Backend-only local operator secret for canonical apply.
- Frontend secret held in React memory and cleared after apply.

## Key files

- `apps/api/src/nexus/souls/vision/`
- `apps/api/alembic/versions/20261208_0002_vision_data_core.py`
- `apps/api/tests/test_vision.py`
- `apps/web/src/souls/vision/VisionDataWorkspace.tsx`
- `apps/web/src/shared/api/visionApi.ts`
- `compose.yaml`
- `.env.example`
- `docs/tracking/IMPLEMENTATION_PLAN.md`
- `docs/tracking/stage-reports/STAGE_2_COMPLETION_REPORT_2026-12-08.md`

## Verification evidence

Use the Stage 2 completion report for exact commands and outcomes. Important evidence includes 10 passing backend tests, 2 passing frontend tests, Ruff/typecheck/lint/build success, Alembic downgrade/upgrade success, live API/web smoke, raw hash persistence across API restart and real missing/invalid/valid/replay operator authorization behavior.

## Runtime configuration

Set `NEXUS_VISION_OPERATOR_SECRET` in the backend `.env` before canonical apply. Leave it unset or a placeholder to keep apply disabled. Do not place it in frontend variables or source. The frontend prompts the local operator for the secret and does not persist it.

## Known limitations

- Initial CSV support is intentionally flattened.
- Player-game-stat import remains limited pending an approved richer contract.
- Live providers and Stage 3 corrections are deferred.
- Starlette/HTTPX test-client emits one deprecation warning.

## Instructions for the next completely new VS Code agent

1. Read `README.md`, `docs/06_AGENTS.md`, `docs/CHATGPT_PROJECT_WORKFLOW.md`, `docs/tracking/CURRENT_STAGE.md`, `docs/tracking/BUILD_TRACKER.md` and this handover.
2. Read the Stage 2 completion report and relevant Stage 2 API/database/security documentation.
3. Do not begin a later stage until owner/ChatGPT acceptance and explicit new-stage authorization.
4. Do not modify or reuse old BlvcEnterprise resources.
5. Replace `docs/tracking/IMPLEMENTATION_PLAN.md` with only the next-stage plan in a new session.
6. Preserve the existing migration, source, lockfiles, tests, raw volume and Stage 2 evidence.
