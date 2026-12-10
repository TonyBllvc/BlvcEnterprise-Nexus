# Stage 2 Remediation Handover

## Purpose

This handover describes the verified Stage 2 remediation implementation and the exact state left for owner/ChatGPT review. It is self-contained and does not rely on prior chat memory.

## Current state

- Stage 0: accepted.
- Stage 1: accepted.
- Stage 2 original implementation: superseded by remediation evidence.
- Stage 2 remediation: implemented and verified.
- Stage 2 acceptance: pending.
- Stage 3: not authorized.

## Required safety evidence

The R0 backup/restore gate passed before source or working-database changes:

- Backup: `C:\Users\Dell\Documents\Programmes\Personal\scheme-project\stage2-r0-backups\20261210T052130Z`
- Database dump: 29,974 bytes, SHA-256 `9cb8e5298c50ae9b594eba7f700555b5f9ff5504039014617ac5ec88fb4dad1e`
- Raw archive: 1,536 bytes, SHA-256 `1a2f843d9d8ed23c3bdd2fa4517c30336462560a360bdf4d28ad34cada22862d`
- Free capacity: 157.246 GiB; required capacity: 1.008 GiB.
- Isolated restore database reached `20261208_0002 (head)`.
- Isolated API was live and database-ready.
- Working database/raw volume were unchanged by restoration testing.

## Implemented remediation

- Forward migration `20261210_0003` with exact participant triggers, result/status/period consistency, source lineage, import items, aliases, operations, revisions, corrections and orphan records.
- Durable raw storage with fsync, atomic publish, collision prevention, read-back hash/length verification and orphan reconciliation.
- Per-record JSON/CSV staging and exact JSON Pointer quarantine.
- Source-aware competition/season/team/player reconciliation with explicit operator decisions.
- Atomic apply, advisory-lock serialization, operation fingerprint, exact replay, rollback and separate failure-state persistence.
- API routes for items, decisions, operations, orphans and authorized operator actions.
- Frontend rendering for record outcomes, quarantine, reconciliation, operation state and storage recovery.
- No predictions, odds, EV, betting, live providers or Stage 3 behavior.

## Working runtime state

- Working database: `nexus`
- Alembic: `20261210_0003 (head)`
- Working database logical size: 9,590,463 bytes
- Working canonical/raw/audit counts: zero
- Working raw volume: 0 files / 0 bytes
- API: healthy at `http://127.0.0.1:18000`
- Web: available at `http://127.0.0.1:18080/vision/data`
- PostgreSQL: healthy at `127.0.0.1:15432`
- Redis: healthy at `127.0.0.1:16379`
- Old `BlvcEnterprise` resources were not modified or reused.

## Verification commands

```powershell
docker compose -f compose.yaml build nexus-api nexus-worker nexus-web
docker compose -f compose.yaml run --rm --no-deps nexus-api alembic -c /app/alembic.ini upgrade head
docker compose -f compose.yaml up -d nexus-api nexus-worker nexus-web
docker compose -f compose.yaml exec -T nexus-api pytest -q
docker compose -f compose.yaml exec -T nexus-api ruff check src tests
docker compose -f compose.yaml exec -T nexus-api alembic current
```

Frontend:

```powershell
Set-Location apps\web
npm ci
npm test
npm run lint
npm run typecheck
npm run build
```

Results:

- Backend: 76 passed, one existing Starlette/HTTPX deprecation warning.
- Backend Ruff: passed.
- Backend compileall: passed.
- Frontend tests: 2 passed.
- Frontend lint/typecheck/build: passed.
- Isolated R7 restore and full suite: 76 passed.
- Migration downgrade/upgrade tests: passed only in isolated disposable resources.

## Key files

- `apps/api/alembic/versions/20261210_0003_stage2_remediation.py`
- `apps/api/src/nexus/souls/vision/`
- `apps/api/tests/test_vision_remediation_db.py`
- `apps/api/tests/test_vision_storage.py`
- `apps/api/tests/test_vision_reconciliation.py`
- `apps/api/tests/test_vision_apply.py`
- `apps/api/tests/test_vision_api_remediation.py`
- `apps/web/src/shared/api/visionApi.ts`
- `apps/web/src/souls/vision/VisionDataWorkspace.tsx`
- `docs/tracking/stage-reports/STAGE_2_REMEDIATION_COMPLETION_REPORT_2026-12-10.md`

## Operator configuration

- Configure `NEXUS_VISION_OPERATOR_SECRET` only in the backend environment.
- Never place it in `VITE_*`, source, logs, responses or audit records.
- The frontend keeps the secret in React memory and clears it after protected actions.
- Missing/unconfigured authorization fails closed.

## Known limitations

- Initial CSV support remains intentionally limited unless JSON columns provide richer structures.
- Raw-retention policy remains unchanged and requires owner approval.
- One Starlette/HTTPX test-client deprecation warning remains.
- No provider adapters, odds, EV, betting, models or Stage 3 correction behavior was added.

## Acceptance and next step

Stage 2 remediation is implemented and verified. Owner and ChatGPT acceptance is still required before Stage 3 authorization.
