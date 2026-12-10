# Changelog

## 2026-12-10 — Stage 2 remediation completed

- Added forward-only migration `20261210_0003` with fixture participant triggers, result/period consistency, lineage, import items, reconciliation, operations, revisions, corrections and orphan records.
- Added durable raw storage with atomic publication, fsync, read-back hash/length verification and orphan reconciliation.
- Added per-record JSON/CSV staging, exact JSON Pointer quarantine and player/period persistence contracts.
- Added source-aware alias resolution and explicit operator reconciliation decisions.
- Added transactional apply, advisory-lock concurrency, exact replay, rollback and separate failure-state persistence.
- Added remediation API routes and frontend record, decision, operation and recovery surfaces.
- Passed R0 backup/restore gate, isolated migration/data tests, 76 backend tests, frontend tests/lint/typecheck/build and live runtime smoke.
- Stage 2 remains pending owner/ChatGPT acceptance.

## 2026-12-08 — Stage 2 planning revision completed

- Recorded Stage 1 acceptance by the owner and ChatGPT.
- Updated `CURRENT_STAGE.md` and `BUILD_TRACKER.md` to show Stage 2 as planned, not implemented.
- Replaced `docs/tracking/IMPLEMENTATION_PLAN.md` with the complete revised Stage 2 plan.
- Expanded the plan with canonical basketball field definitions, immutable raw-file storage, import transaction/idempotency rules and a server-side local-operator apply boundary.
- Verified Stage 1 backend/frontend lockfile versions and documented the corrected TanStack Router references.
- No application code, migration, database, container or cleanup action was performed.

## 2026-12-06 — Stage 1 implementation completed

- Added isolated `blvcenterprise-nexus` Compose services, networks and volumes.
- Added FastAPI, SQLAlchemy, Alembic, PostgreSQL, Redis and Celery foundations.
- Added React/Vite/Tailwind/Redux/Router shell and the five-soul registry.
- Added disabled-by-default local notification audio settings using the existing WAV assets.
- Verified backend, frontend, migration, Docker, worker and dependency-outage behavior.
- Stage 1 was accepted by the owner and ChatGPT.

## 2026-12-06 — Stage 1 implementation authorization

- Corrected stale pre-acceptance wording in `docs/tracking/CURRENT_STAGE.md`.
- Recorded Batch 1 complete and Stage 1 remaining work authorized and in progress.
- Updated Batch 1 completion evidence and tracker status.

## 2026-12-06 — Stage 1 Batch 1 tracking foundation

- Recorded owner acceptance of Stage 0 and activated Stage 1.
- Added `docs/tracking/stage-reports/` and `docs/tracking/handovers/`.
- Added the synchronized temporary `docs/tracking/IMPLEMENTATION_PLAN.md` review copy.
- Documented the mandatory fresh VS Code agent session and replace-only plan-copy workflow.
- No application code, Docker infrastructure, dependencies or lockfiles were initialized in this batch.

## 2026-12-03 — Documentation baseline prepared

- Established BlvcEnterprise Nexus v2.2 identity.
- Updated soul registry to five positions and made BLVCVision the active basketball soul.
- Preserved CourtVision as the basketball intelligence engine name.
- Added central platform/soul theme configuration and stable brand asset locations.
- Added component behaviour settings and notification sound configuration.
- Added original local notification WAV prototype assets.
- Added operational intelligence, durable workflows, match lifecycle correction and local LLM specifications.
- No application code or infrastructure was initialized.
# 2026-12-08 — Stage 2 implemented

- Added strict BLVCVision JSON/CSV contracts, raw import receipts and named-volume storage.
- Added Stage 2 canonical competition, season, team, player, fixture, result and box-statistics schema.
- Added import preview, quarantine quality reports, canonical apply audit and local operator authorization.
- Added BLVCVision data-workspace routes and canonical/read/import/apply frontend interactions.
