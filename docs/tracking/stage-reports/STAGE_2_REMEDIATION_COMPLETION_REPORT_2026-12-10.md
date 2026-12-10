# Stage 2 Remediation Completion Report

- Date: 2026-12-10
- Objective: Remediate the verified Stage 2 deficiencies in R0-R7 without modifying the old application or weakening safety boundaries.
- Status: Implemented and verified; owner and ChatGPT acceptance remains pending.

## Objective and scope

The remediation implemented forward-only database integrity, independent staging/quarantine, source-aware identity reconciliation, durable raw receipt storage, atomic apply/idempotency/concurrency behavior, operator-authorized API/UI recovery surfaces, isolated verification, and a verified backup/restore gate.

No predictions, odds, expected value, betting, live providers, Stage 3 correction automation, ML, or future-stage behavior was introduced.

## R0 baseline and backup gate

Accepted backup destination:

- `C:\Users\Dell\Documents\Programmes\Personal\scheme-project\stage2-r0-backups\20261210T052130Z`
- Database dump: `nexus-database-20261210T050921Z.dump`, 29,974 bytes
- Raw archive: `nexus-raw-imports-20261210T050921Z.tar`, 1,536 bytes
- Raw files: 0

Capacity:

- Destination filesystem: NTFS
- Free capacity: 168,841,625,600 bytes / 157.246 GiB
- Required capacity: 1,082,652,351 bytes / 1.008 GiB
- Safety margin: 1 GiB minimum plus 25% of measured backup footprint
- Capacity gate: passed
- NTFS does not expose Linux inode counts; the bounded artifact count was recorded instead.

Independent checksum verification:

- Database SHA-256: `9cb8e5298c50ae9b594eba7f700555b5f9ff5504039014617ac5ec88fb4dad1e`
- Database `certutil` SHA-256: `9cb8e5298c50ae9b594eba7f700555b5f9ff5504039014617ac5ec88fb4dad1e`
- Raw archive SHA-256: `1a2f843d9d8ed23c3bdd2fa4517c30336462560a360bdf4d28ad34cada22862d`
- Raw archive `certutil` SHA-256: `1a2f843d9d8ed23c3bdd2fa4517c30336462560a360bdf4d28ad34cada22862d`
- Independent match: passed
- Raw archive integrity: passed

Isolated restore:

- PostgreSQL container: `blvcenterprise-nexus-r0-postgres-20261210t052130`
- PostgreSQL volume: `blvcenterprise-nexus-r0-postgres-20261210t052130`
- Raw volume: `blvcenterprise-nexus-r0-raw-20261210t052130`
- Network: `blvcenterprise-nexus-r0-20261210t052130`
- API container: `blvcenterprise-nexus-r0-api-20261210t052130`
- Restored database: `nexus_r0_restore`
- Restored Alembic revision: `20261208_0002 (head)`
- Restored raw files: 0
- API live: `{"status":"alive"}`
- API database ready: `{"status":"ready"}`
- Missing-import endpoint: HTTP 404 with a stable validation error

Working-resource preservation:

- Working database remained at `nexus`, Alembic `20261208_0002`, logical size 8,910,527 bytes before R0.
- Working database and raw-volume counts remained zero before and after restoration testing.
- Working raw volume remained 0 bytes and 0 files.
- Working PostgreSQL/raw volume creation timestamps and mountpoints remained unchanged.
- Restoration used only the uniquely named isolated resources above.

## R1 data model migration

Added forward migration:

- `apps/api/alembic/versions/20261210_0003_stage2_remediation.py`
- Revision: `20261210_0003`
- Down revision: `20261208_0002`

Implemented:

- Exact fixture participant set with deferred PostgreSQL constraint triggers.
- Fixture/result/status/verification consistency triggers.
- Fixture period persistence and overtime/total consistency.
- Source registry and source lineage.
- Import items, reconciliation decisions, apply operations, revisions, corrections and storage-orphan records.
- Fixture lineup and composite player-stat relationships.
- Source-aware competition, season, team and player aliases.
- Non-negative and shooting/rebound checks.
- Operation-key fingerprints and unique operation semantics.
- Fail-closed legacy migration guards for unresolvable verified-result lineage and player membership.

Historical migrations were not modified:

- `20261206_0001_initial_baseline.py`: `26463538f4d9b4f4027e4eb0fa64f5721a270719974ecac27cc020c3492af14f`
- `20261208_0002_vision_data_core.py`: `93bb1d6fd1542807cceb0b42ca81d99960c6b7fcb3bb7cfea57920531b45916d`

R1 verification:

- Isolated upgrade to `20261210_0003`: passed.
- Isolated downgrade to `20261208_0002`: passed.
- Isolated re-upgrade to head: passed.
- 42 direct PostgreSQL constraint tests: passed.
- Existing Stage 2 canonical/team-stat/raw data preservation test: passed.
- Ambiguous verified-result legacy guard: failed closed as required.

## R2 raw receipt remediation

Implemented:

- UUID storage keys with safe suffixes.
- Exclusive temporary-file creation.
- Full write, flush and `fsync`.
- Atomic no-overwrite publication with directory `fsync`.
- Published-file read-back SHA-256 and byte-length verification.
- Contract-invalid raw receipt persistence.
- Duplicate/database-failure orphan persistence.
- Missing-file and missing-receipt reconciliation reports.
- No automatic raw-file deletion.

R2 verification:

- Exact-byte preservation: passed.
- Tamper detection: passed.
- Collision never overwrites: passed.
- Duplicate receive leaves a second file as an orphan: passed.
- Real PostgreSQL persistence failure after storage leaves a database-failure orphan: passed.
- Orphan reconciliation for missing receipt and missing file: passed.
- 13 storage/API tests: passed.

## R3 import staging and quarantine

Implemented:

- Per-record JSON and CSV validation.
- Independent valid staging and invalid quarantine.
- Exact JSON Pointer field paths.
- Duplicate record identity quarantine.
- Partial-import state `partially_failed`.
- Strict player statistics, decimal minutes and explicit lineup evidence.
- Period-score contract persistence path.
- CSV JSON columns for `period_scores`, `team_statistics`, `player_statistics`, and `source_ids`.

R3 verification:

- Valid JSON and CSV convergence: passed.
- Partial valid/quarantined import: passed.
- Exact `/fixtures/1/away_team_id` quarantine pointer: passed.
- Player/team relationship and lineup evidence checks: passed.
- Duplicate fixture identity quarantine: passed.
- 17 staging/API tests: passed.

## R4 identity reconciliation

Implemented:

- Source-aware competition, season, team and player aliases.
- Exact external-ID resolution.
- Source-specific and source-free ambiguity.
- Exact-versus-alias conflict reporting.
- Player resolution only with valid fixture/team lineup evidence.
- Explicit operator approval/rejection decisions.
- Source metadata conflict rejection.
- No fuzzy merge or silent identity overwrite.

R4 verification:

- Source-specific alias resolution: passed.
- Source-free ambiguity: passed.
- Exact-versus-alias conflict: passed.
- Player lineup requirement: passed.
- Operator approval and alias recording: passed.
- Source metadata conflict: passed.
- 5 reconciliation tests: passed.

## R5 apply transaction and concurrency

Implemented:

- Server authorization before apply work.
- Advisory-lock serialization by operation key.
- Operation fingerprint and exact replay.
- Revalidation of raw hash, byte length, staged items and canonical candidates.
- Atomic canonical fixture/result/period/stat/lineup/source/revision apply.
- Rollback of canonical/staging/audit/lineage/outcome writes.
- Separate failure-state transaction after rollback.
- Durable recovery evidence for failure-state persistence failure.
- Retry of interrupted operations without duplicate canonical rows.
- Changed-operation-key conflict.

R5 verification:

- Atomic apply and exact replay: passed.
- Concurrent apply serialization: passed.
- Period-trigger rollback with separate failure persistence: passed.
- Failure-state persistence failure returns recovery-required: passed.
- Interrupted operation retry: passed.
- Changed operation key conflict: passed.
- 6 apply integration tests: passed.

## R6 API and frontend

Added API routes:

- `GET /api/v1/vision/imports/{dataset_id}/items`
- `GET /api/v1/vision/reconciliation-decisions`
- `POST /api/v1/vision/reconciliation-decisions/{decision_id}/approve`
- `POST /api/v1/vision/reconciliation-decisions/{decision_id}/reject`
- `GET /api/v1/vision/operations/{operation_key}`
- `GET /api/v1/vision/storage/orphans`
- `POST /api/v1/vision/storage/orphans/reconcile`

Frontend:

- Typed RTK Query endpoints for items, decisions, operations and orphans.
- Record outcome and quarantine rendering.
- Operator identity decision UI.
- Apply operation state.
- Raw storage reconciliation and orphan reporting.
- Secret remains React memory only and is cleared after protected actions.

R6 verification:

- OpenAPI route presence: passed.
- Authorization behavior: 401 invalid/missing secret, 503 unconfigured capability.
- Items/operation/orphan API: passed.
- Operator decision API: passed.
- Frontend tests: 2 passed.
- Frontend lint: passed.
- Frontend typecheck: passed.
- Frontend production build: passed, 2323 modules transformed.

## R7 verification and working migration

Exact commands:

```powershell
docker compose -f compose.yaml build nexus-api nexus-worker nexus-web
docker compose -f compose.yaml run --rm --no-deps nexus-api alembic -c /app/alembic.ini current
docker compose -f compose.yaml run --rm --no-deps nexus-api alembic -c /app/alembic.ini upgrade head
docker compose -f compose.yaml run --rm --no-deps nexus-api alembic -c /app/alembic.ini current
docker compose -f compose.yaml up -d nexus-api nexus-worker nexus-web
docker compose -f compose.yaml exec -T nexus-api pytest -q
docker compose -f compose.yaml exec -T nexus-api ruff check src tests
docker compose -f compose.yaml exec -T nexus-api alembic current
```

Results:

- Working database pre-migration revision: `20261208_0002`.
- Working database post-migration revision: `20261210_0003 (head)`.
- Working database logical size after migration: 9,590,463 bytes.
- Working canonical/raw/audit counts: all zero.
- Working raw volume: 0 files, 0 bytes.
- API `/health/live`: HTTP 200 `{"status":"alive"}`.
- API `/health/ready/database`: HTTP 200 `{"status":"ready"}`.
- Web `/vision/data`: HTTP 200.
- OpenAPI: HTTP 200.
- API, worker, web, PostgreSQL and Redis: healthy/running.
- Full backend suite: 76 passed, one existing Starlette/HTTPX deprecation warning.
- Backend Ruff: passed.
- Backend compileall: passed.
- Frontend tests: 2 passed.
- Frontend lint/typecheck/build: passed.
- Isolated R7 restore from the R0 dump, upgrade to head and full suite: 76 passed.

## Files changed

- `apps/api/alembic/versions/20261210_0003_stage2_remediation.py`
- `apps/api/src/nexus/souls/vision/models.py`
- `apps/api/src/nexus/souls/vision/contracts.py`
- `apps/api/src/nexus/souls/vision/service.py`
- `apps/api/src/nexus/souls/vision/storage.py`
- `apps/api/src/nexus/souls/vision/reconciliation.py`
- `apps/api/src/nexus/souls/vision/apply.py`
- `apps/api/src/nexus/souls/vision/api.py`
- `apps/api/tests/test_vision_remediation_db.py`
- `apps/api/tests/test_vision_storage.py`
- `apps/api/tests/test_vision_reconciliation.py`
- `apps/api/tests/test_vision_apply.py`
- `apps/api/tests/test_vision_api_remediation.py`
- `apps/api/tests/test_vision.py`
- `apps/web/src/shared/api/visionApi.ts`
- `apps/web/src/souls/vision/VisionDataWorkspace.tsx`
- `apps/web/src/souls/vision/VisionDataWorkspace.test.tsx`
- Related implementation, API, database, security, test, tracking and stage-report documents.

## Security and integrity

- Apply authorization is checked before opening a canonical transaction.
- Operator secret is never stored in browser storage, logs, responses or audit records.
- Raw bytes remain outside PostgreSQL and are not deleted automatically.
- Canonical changes are transactionally atomic.
- Failure-state persistence is separate and cannot imply successful apply.
- Ambiguous identities require explicit operator decisions.
- No historical facts or aliases were inferred during migration.
- The working database was migrated only after the R0 backup and restore gate passed.
- The working raw-import volume was not modified by remediation testing or migration.
- Old `BlvcEnterprise` resources were not modified or reused.

## Known limitations and unresolved issues

- The initial CSV contract remains intentionally flattened unless JSON columns are used for richer structures.
- A future retention policy for raw imports requires owner approval.
- The Starlette/FastAPI/HTTPX test client emits one deprecation warning; dependency changes remain deferred.
- No provider adapters, live data, odds, EV, betting, models or Stage 3 correction automation are implemented.
- Stage 2 remains unaccepted until owner and ChatGPT review this evidence.

## Deviations

- The original Stage 2 completion report claimed a downgrade/upgrade cycle against the working database. This remediation does not repeat that practice; isolated downgrade testing was used only for migration syntax/reversibility.
- The original Stage 2 apply endpoint was replaced with the remediated transaction service; no architecture or product scope changed.
- The remediation migration is a single forward revision `20261210_0003`; no historical migration was rewritten.

## Acceptance

The implementation is complete and verified for the approved remediation scope. Formal acceptance remains pending.
