# Stage 2 Remediation Implementation Plan

## 1. Authorization and scope

- Project: BlvcEnterprise Nexus v2.2
- Active product: BLVCVision / CourtVision
- Stage: remediation of Stage 2 — BLVCVision basketball data core
- Stage 2 status: not accepted
- Stage 3 status: not authorized
- This plan is planning only. No implementation or source/document mutation is authorized.
- The working database, Docker volumes, network, containers and resources belonging to the old application remain untouched.
- Never run `alembic downgrade base` against the working database.
- Never reset, recreate or delete the working database, Nexus/PostgreSQL volume, raw-import volume or existing records.
- Implementation must begin only after ChatGPT and owner approval.
- The remediation migration is forward-only for every working-database operation.
- Preserve `20261206_0001_initial_baseline.py` and `20261208_0002_vision_data_core.py` unchanged.
- Never use an Alembic downgrade, table drop or database reset as an implementation or recovery strategy.

## 2. Verified current implementation state

The following is established from repository files and read-only runtime inspection:

- Stage 1 is documented as accepted.
- Stage 2 migration `20261208_0002` is the current Alembic head.
- Stage 2 migration revision adds competitions, seasons, teams, aliases, players, fixtures, fixture results, team/player game statistics, raw-import metadata and apply audit tables.
- The working Nexus PostgreSQL container and Compose project are isolated under `blvcenterprise-nexus`.
- Read-only inspection returned revision `20261208_0002 (head)`.
- Read-only row counts on 2026-12-08 were zero for every Stage 2 canonical, raw-import and audit table.
- The raw-import named volume exists with name `blvcenterprise-nexus_raw_import_data`.
- Backend modules exist at `apps/api/src/nexus/souls/vision/{contracts,models,service,storage,auth,api}.py`.
- Frontend data workspace/API modules exist under `apps/web/src/souls/vision/` and `apps/web/src/shared/api/visionApi.ts`.
- Tests are presently minimal: contract/timestamp/parse, authorization lookup and frontend workspace tests.
- The completion report/handover claim 10 passing backend tests and live smoke evidence, but the report is not evidence that the remediation requirements below are implemented.

## 3. Historical downgrade investigation

### Known

- Stage 1 migration `20261206_0001` is the baseline revision and creates/drops only `platform_health_probe`.
- Stage 2 migration `20261208_0002` declares `down_revision = "20261206_0001"`.
- Its `downgrade()` drops every Stage 2 table in dependency-safe reverse order.
- The migration therefore means that a completed downgrade to base deletes Stage 2 table definitions and all data in those tables. An upgrade recreates empty Stage 2 tables.
- Completion evidence states that `alembic downgrade base; alembic upgrade head; alembic current` was run and ended at head.
- The completion report states smoke rows and a raw file were removed after verification.
- No repository backup, logical database dump, restore artifact, checksum manifest or downgrade log was found by file inspection.
- Docker volume metadata confirms the PostgreSQL and raw-import volumes existed, but does not recover historical row contents.
- No backup evidence was found for the pre-downgrade database state.

### Not knowable from available evidence

- The exact pre-downgrade row counts for every table.
- Whether any real or smoke data existed before the downgrade.
- Whether pre-downgrade canonical records, raw-import metadata or raw bytes were exported or preserved.
- Whether row identities or audit history survived or were recreated.
- Whether the downgrade produced a transient or persistent data loss beyond the rows later observed as zero.
- Whether the downgrade operation was executed with a backup, and whether that backup still exists outside the repository.

No historical row count or preservation claim will be made in remediation documentation unless the owner supplies verifiable backup/dump evidence or database artifacts with timestamps and checksums.

## 4. Exact deficiencies and evidence

### 4.1 Database constraints

1. Team-game stats can reference a team that did not participate.
   - Evidence: `vision_team_game_stat.fixture_id` and `team_id` are independent foreign keys in `20261208_0002_vision_data_core.py`; no composite FK or trigger checks the team against fixture home/away IDs.

2. Player-game stats can reference invalid fixture/team/player combinations.
   - Evidence: `vision_player_game_stat` has independent fixture, team and player foreign keys and no composite relationship constraint or trigger.

3. Optional team/player statistical values have incomplete non-negative enforcement.
   - Evidence: the migration has team shooting made/attempted checks only for the mandatory shooting fields, with no checks for optional rebounds, assists, steals, blocks, turnovers or fouls. Player game-stat has only a minutes check.

4. Fixture/result status consistency is not enforced.
   - Evidence: fixture status has an enum check, but no DB rule forbids a result for a non-completed fixture or requires a result for completed status.

5. Result verification-state consistency is incomplete.
   - Evidence: verification can be `unverified` or `verified`, but database rules do not relate verification evidence/completed-at/status or period consistency.

6. Period/overtime facts are not persistable canonically.
   - Evidence: Pydantic `FixtureResult.period_scores` exists, but no migration column/table persists period/overtime line items. Only `went_to_overtime` is stored.

7. Relationship uniqueness and aliases need stronger reconciliation enforcement.
   - Evidence: alias uniqueness is `(team_id, alias, source_id)` but PostgreSQL permits duplicate NULL `source_id` rows. Alias resolution is not implemented. Roster/membership or fixture-player-team relationships are absent.

8. Result/source lineage is weak.
   - Evidence: `vision_fixture_result.source_ids` is JSONB and is not a foreign-keyed source lineage model.

### 4.2 Import and reconciliation

1. Invalid envelope validation preserves no raw receipt.
   - Evidence: `submit_import()` parses and validates before `RawImportStorage.write_atomic()` and returns 422 without creating a receipt.

2. Independent valid-record staging/quarantine is absent.
   - Evidence: Pydantic validation failure returns one envelope-level result and no per-record staged-valid/quarantined record model. The apply function requires `quarantine == []`.

3. Aliases are defined but not resolved.
   - Evidence: `TeamAlias` and `PlayerAlias` tables exist; `apply_import()` looks only at canonical `external_id` values and creates teams directly from submitted IDs.

4. Canonical identity reconciliation is incomplete.
   - Evidence: no competition alias, season alias, team conflict policy, player reconciliation, ambiguity report or operator decision workflow exists.

5. Source lineage is incomplete.
   - Evidence: no source-registry table or import-item provenance table is used. `FixtureResult.source_ids` is the only source reference and apply ignores `HistoricalResultsEnvelope.sources`.

6. Player data contract is not applied.
   - Evidence: `HistoricalFixture` has no player-statistics field and `apply_import()` never writes `vision_player_game_stat`.

7. Period scores are validated but discarded.
   - Evidence: `FixtureResult.period_scores` is Pydantic-only and `apply_import()` does not persist or reconcile it.

### 4.3 Transaction and concurrency

1. Logical-record atomicity is untested at database level.
   - Evidence: apply loops in one SQLAlchemy transaction, but no focused rollback test proves canonical fixture/result/stat/audit changes all roll back together.

2. Idempotency is incomplete for a missing key.
   - Evidence: the audit unique constraint permits PostgreSQL NULL duplicate keys. Replay behavior is then driven primarily by raw state rather than a stable operation key.

3. Replay is a conflict, not a completed idempotent result.
   - Evidence: `apply_import()` returns 409 for prior audit/state instead of a stable replay response with the original outcome.

4. Apply revalidation is insufficient.
   - Evidence: existing fixtures are not rewritten or reconciled; stale or conflicting external identity submissions can produce DATA_CONFLICT or be ignored depending on code path.

5. No durable item-level apply workflow exists.
   - Evidence: there is no import item table, checkpoint state or interrupted-work recovery record.

6. Authorization behavior is fail-closed but operator identity is coarse.
   - Evidence: secret dependency runs before apply work and `actor="local-operator"` is recorded. It is safe as a capability check, but no distinct operator identity or approval record exists.

### 4.4 Raw storage

1. No read-back hash/byte-length verification.
   - Evidence: `write_atomic()` calculates the hash and length from the in-memory input and never reads the target back.

2. Database failure after file write can leave an orphan.
   - Evidence: `submit_import()` writes storage before opening the database transaction and generic exception handling does not remove the newly written file.

3. Duplicate receive leaves storage cleanup timing dependent on database state.
   - Evidence: duplicate receive deletes only the newly written file after the database lookup, but concurrent submission/integrity races are not compensated.

4. `temporary.replace(target)` does not guarantee durability.
   - Evidence: storage has no file `fsync`, directory `fsync`, target collision guard or post-write read-back verification.

5. Orphan reconciliation is absent.
   - Evidence: no orphan scan/report/reconciliation endpoint or startup job exists.

6. Contract-invalid raw imports are not receipted.
   - Evidence: validation occurs before storage and no raw record/file exists for invalid JSON/CSV submissions.

### 4.5 Tests and destructive evidence

1. Existing tests do not establish isolated PostgreSQL constraint behavior.
2. Existing tests do not create independent valid/quarantined record sets.
3. Existing tests do not test concurrent apply or transaction rollback against canonical tables.
4. Existing tests do not verify read-back raw hash/length or orphan recovery.
5. Existing smoke cleanup allegedly removed canonical records and a raw file. That cleanup is not a repeatable or isolated test strategy.
6. The completion report says migration downgrade/upgrade passed but does not provide a database backup and restore result.

## 5. Required data model corrections

Implement through a new forward migration only. Do not amend or rewrite the Stage 2 migration as a remediation shortcut without a migration review.

### 5.1 Canonical period/result model

Add a typed fixture-period table, or equivalent approved schema, containing:

- fixture ID
- period number or source-defined period type
- home/away period scores
- overtime flag derived from period type only when a source explicitly supplies it
- source/import lineage
- uniqueness `(fixture_id, period_number/type)`

Keep `went_to_overtime` consistent with explicit period presence, not scheduled time.

### 5.2 Provenance model

Add source and lineage records that remain connected to:

- raw imports
- dataset/import items
- fixture and fixture result revisions
- team/player game-stat revisions
- source publication/retrieval timestamps
- verification evidence/status
- applied canonical revision

Do not rely only on JSONB arrays.

### 5.3 Import workflow model

Add:

- import item/job row per logical record
- item type
- source record identity/pointer
- validation state
- staged canonical candidate IDs
- quarantine reason/code and submitted value
- ambiguity/conflict state
- checkpoint/state transitions
- attempts, timestamps and recovery information

An import may be `received`, `parsing`, `staged`, `applied`, `partially_failed` or `failed`; state transitions must be constrained and auditable.

### 5.4 Identity reconciliation model

Add canonical external identity/alias tables with source-aware uniqueness and operator decisions. Proposed decisions require explicit values such as:

- resolved canonical entity
- ambiguous candidates
- conflict reason
- submitted alias/external ID
- source/context
- operator or policy decision
- review time

Aliases must not make a fuzzy match canonical without operator approval.

### 5.5 Constraints

At minimum, add:

- Cross-table integrity design is mandatory for every relational requirement below. A plain `CHECK` constraint cannot inspect another table.
- Completed-fixture/result consistency:
  - implement a canonical result table keyed one-to-one by `fixture_id`;
  - enforce the completed/non-completed distinction with a database constraint trigger or equivalent transaction-level invariant;
  - recommended preferred design: the service applies fixture status and result in the same transaction, while a PostgreSQL constraint trigger validates the final fixture/status/result pair and rejects impossible writes;
  - ordinary FKs enforce existence, the trigger is a design candidate for cross-row consistency, and a trigger must be covered by direct SQL and service tests;
  - do not add only a Pydantic/service check as the database-level enforcement.
- Team participation:
  - add an explicit `vision_fixture_participant` table with at least `(fixture_id, team_id, side)`;
  - `fixture_id` has a foreign key to `vision_fixture.id`;
  - `team_id` has a foreign key to `vision_team.id`;
  - `side` is constrained to exactly `home` or `away`;
  - enforce exactly one row per side with `UNIQUE(fixture_id, side)`;
  - enforce that a team cannot occupy both sides of the same fixture with `UNIQUE(fixture_id, team_id)`;
  - require exactly one home row and exactly one away row for every canonical fixture, no third or unrelated side/team, and exact matches to `fixture.home_team_id`/`fixture.away_team_id`;
  - implement this cross-table exact-set invariant with deferred PostgreSQL constraint triggers on both `vision_fixture` and `vision_fixture_participant`, configured `DEFERRABLE INITIALLY DEFERRED`;
  - the trigger validation will count the participant rows, verify one home and one away, verify the home participant team is exactly `fixture.home_team_id`, verify the away participant team is exactly `fixture.away_team_id`, and verify the teams are different;
  - because fixture creation and participant creation occur in the same transaction, deferred triggers permit both inserts before validating the final committed state;
  - fixture insert/update, participant insert/update/delete and participant team/side changes must all run the same deferred validation before commit;
  - fixture update of home/away team or delete must revalidate or be blocked before an inconsistent state can remain;
  - add `ON DELETE RESTRICT` for fixture and team participants where appropriate so direct deletes cannot remove one side of an existing invariant without explicit supported reconciliation;
  - add composite foreign keys `(fixture_id, team_id)` from team-game/player-game stat tables to `vision_fixture_participant(fixture_id, team_id)`; ordinary uniqueness and FKs ensure game-stat rows refer to participating teams;
  - no additional participant row may be inserted, even for an otherwise valid team, because exactly-one-side uniqueness and the deferred exact-set trigger reject it.
- Player/team/fixture membership:
  - add an explicit roster/membership or fixture-lineup table with `(fixture_id, team_id, player_id)` and source/coverage state;
  - player-game-stat must use a composite FK `(fixture_id, team_id, player_id)` when PostgreSQL relationship data is available;
  - absent or unverified roster evidence must quarantine or mark unavailable rather than inventing membership;
  - if the approved contract cannot establish roster membership, add a dedicated exact relationship table and require it for player-stat apply.
- Ordinary FKs, unique constraints and scalar CHECK constraints remain required for existence, uniqueness and non-negative/shooting ranges.
- Any trigger, trigger function or deferred constraint must be isolated, migration-reviewed, tested for insert/update/delete paths and documented as to why ordinary FKs/checks are insufficient.
- non-negative checks for every optional count and decimal player minutes.
- player shooting made <= attempted checks where both fields are present.
- team/player total-rebound consistency only when source contract supplies all required fields; otherwise mark unavailable and do not derive silently.
- fixture status/result consistency:
  - completed fixture requires exactly one result with completed timestamp/evidence according to the approved contract;
  - non-completed fixture cannot have a canonical result.
- verification consistency:
  - verified result requires source evidence or a referenced verification lineage record;
  - unverified result cannot be promoted merely by import success.
- period count and overtime consistency.
- source-aware alias uniqueness with NULL-safe semantics.
- import item uniqueness for `(dataset_id, record identity, schema_version)`.
- operation key uniqueness with non-NULL key semantics or a separate operation table.

### 5.6 Correction approach

Do not silently update existing facts. Corrections must create a revision or approved correction record and preserve prior values/source lineage. The implementation must decide add/update semantics per entity in one transaction after owner/ChatGPT approval.

## 6. Import reconciliation algorithm

For every submission:

1. Limit and decode bytes.
2. Preserve an immutable raw receipt for the exact original bytes.
3. Validate envelope/media/schema and create or maintain raw receipt state.
4. Parse records independently.
5. Strictly validate each record and exact field pointer.
6. Add independent valid records to the staging area.
7. Add independent invalid records to quarantine.
8. Resolve competition/season context first.
9. Resolve team aliases source/context-aware.
10. Report unambiguous, ambiguous and conflicting team identities separately.
11. Resolve player names/external IDs with player-team-fixture context.
12. Report ambiguous/conflicting identity candidates; do not apply guesses.
13. Reconcile fixture identity within season/context.
14. Reconcile result and periods explicitly.
15. Reconcile team stats and player stats only after all relationships are valid.
16. Detect duplicates and source conflicts.
17. Wait for operator or policy approval on ambiguity/conflict.
18. Apply only a valid, approved, logically complete logical record.

CSV and JSON may use different parsers but must converge on the same staged-record model and quarantine format.

## 7. Transaction and concurrency design

The apply use case will be the transaction boundary:

1. Authorization dependency runs first and may not open a canonical transaction.
2. Confirm payload and operation key.
3. Open one SQLAlchemy session transaction.
4. Lock the raw import and operation row.
5. Re-read and revalidate the raw file hash/length from storage.
6. Revalidate staged item states and canonical candidates.
7. Recheck identity ambiguity/conflict status.
8. Acquire row locks or compare optimistic versions for existing canonical records.
9. Apply logical records atomically.
10. Write item state, audit, lineage and operation outcome in the same transaction.
11. Commit once.
12. Return the original completed outcome for an exact idempotency replay.

On exception:

- roll back the entire apply transaction before any separate failure-state write;
- the apply rollback includes canonical records, staging changes, audit records, provenance/lineage records and operation outcome writes made within that transaction;
- preserve the independently stored immutable raw receipt and its original bytes;
- after rollback has completed, open a separate database transaction to record `failed` or `interrupted` operation state, a classified error, recovery information and UTC timestamps;
- this separate failure-state transaction must be incapable of creating, committing or implying canonical application or a successful apply outcome;
- do not mark the import applied or emit a success-shaped response from a failed apply;
- if the separate failure-state transaction fails, do not claim that the failure state was persisted;
- in the persistence-failure case, expose the operation as requiring recovery and retain its durable operation key, raw receipt key/hash/byte evidence and existing apply evidence for reconciliation;
- a subsequent reconciliation process must be able to identify the unresolved operation and investigate it by operation key rather than guessing the apply outcome.

Two concurrent applies must serialize on one operation/import row and produce one canonical outcome.

## 8. Raw import storage design

Before implementation:

- define a storage interface and exact storage-key format
- use UUID keys and never user filename text
- preserve original filename and media metadata in PostgreSQL
- write to a temp file with exclusive creation
- write all bytes
- flush and `fsync`
- atomically publish to a collision-checked target
- `fsync` the storage directory where supported
- read the published file back
- recompute SHA-256 and byte length
- verify them against the in-memory receipt
- persist receipt and file reference transactionally

Compensating behavior:

- if database receipt persistence fails after file publish, record an orphan candidate instead of silently deleting it
- do not silently overwrite an existing target
- add an orphan reconciliation report that compares files against `vision_raw_import.storage_key`
- provide an operator-visible recovery action that links an orphan only after verification of hash/content/metadata
- never delete or overwrite raw bytes automatically

Every submitted import, including contract-invalid/quarantined input, must have an immutable receipt and original bytes unless receipt persistence fails; in that case storage and response must expose that receipt creation did not complete.

## 9. Backup and migration safety

Before any remediation migration or code write, perform a disk-space and capacity preflight:

1. Measure logical PostgreSQL dump size using an estimate or test dump in isolated/non-destructive form.
2. Measure raw-import volume logical usage and file count.
3. Measure free capacity and inode count at the selected backup destination.
4. Require destination free capacity and inodes to exceed measured/estimated backup footprint by a documented safety margin. The exact margin must be recorded from the operating environment; do not assume a fixed 2x or 3x rule.
5. If destination capacity/inodes are insufficient or destination is inside the working PostgreSQL/raw-import Docker volume, volume mount, container filesystem or old application storage, stop.
6. Select a backup destination outside every working Docker volume and old-application resource, preferably a separate filesystem/directory or external backup volume.
7. Record destination identity/path, available capacity, required capacity estimate, safety margin and preflight timestamp.

Hard backup gate:

1. Create a logical PostgreSQL backup of the working Nexus database.
2. Copy the full raw-import volume to the preflight-approved outside-volume destination.
3. Capture:
   - backup ID
   - UTC timestamp
   - PostgreSQL data and schema version
   - Alembic revision
   - logical dump SHA-256
   - raw archive SHA-256 manifest
   - volume manifest/size
   - Compose file/config snapshot
   - database/volume names
4. Verify the logical dump can be read and inspect its schema/revision.
5. Verify every raw archive checksum and manifest entry.
6. Verify backup file/volume metadata and record successful/failed independent verification steps.
7. Restore the database dump into an isolated throwaway PostgreSQL container/database.
8. Restore raw files into an isolated throwaway storage directory/volume.
9. Start a test API against only the isolated database/storage.
10. Read every raw receipt back and compare hash/length.
11. Verify migration upgrade and remediation constraints in the restored copy.
12. Record restore success, schema current, canonical counts and raw count.

No backup is accepted until the backup command, independent checksum/archive verification and isolated restore all succeed. A successful backup command alone is not sufficient.

If disk preflight, backup creation, independent verification or isolated restoration fails:

- stop immediately;
- do not run an Alembic migration against the working database;
- do not modify the working PostgreSQL or raw-import volume;
- do not modify existing database records or raw files;
- preserve failure evidence and destination partial artifacts for diagnosis;
- report the hard-gate failure as a blocker.

Restoration may only occur in an isolated environment. It may not replace or mount over the working database, working raw volume or old application resources. Do not use Docker volume deletion, prune or destructive `down -v`.

Schema migration execution after approval:

- all working-database schema changes use a new forward-only Alembic migration;
- preserve `20261206_0001_initial_baseline.py` and `20261208_0002_vision_data_core.py` byte-for-byte unchanged;
- retain a forward repair plan
- run upgrade on an isolated database copy first
- migrate one forward revision
- stop on data conversion ambiguity
- do not use a database reset or downgrade to repair test failures
- verify constraints against existing working data before applying online changes
- require owner approval for any legacy-data repair that guesses facts or identities
- never apply `downgrade base`, `downgrade -1`, table drops or a destructive downgrade to the working database.

Migration downgrade testing limits:

- downgrade tests are permitted only against disposable/isolated test databases and test storage;
- isolated downgrade tests may verify that a migration revision remains syntactically reversible or preserve a known upgrade/downgrade contract, but do not use downgrade to recover or validate working data;
- the isolated test database must be destroyed only after the test result is recorded, never by recursively deleting a broad Docker resource or working volume;
- isolated test success is not evidence of working-database data preservation;
- recovery after a failed working migration remains verified backup restore into an isolated environment followed by a separately approved forward repair, never downgrade.

## 10. Scope control and batch traceability

### Mandatory remediation

- database relational constraints for team/player/fixture participation and status/result consistency;
- non-negative and shooting-relation values;
- period/overtime persistence;
- independent valid staging and invalid quarantine;
- alias/identity reconciliation and operator conflict reporting;
- complete source and record lineage;
- atomic apply, rollback and idempotent/concurrent behavior;
- authorization before canonical/staging modification;
- raw read-back/hash/length, failure compensation and orphan reconciliation;
- isolated tests and backup/restore gates.

Mandatory work remains traceable to Sections 4, 5, 6, 7, 8 and 11, and must satisfy Section 12.

### Optional enhancements

- No optional enhancement is part of Stage 2 remediation acceptance unless separately approved.
- UI polish beyond exposing required quarantine/conflict/recovery state is not required.
- Additional provider support, provider adapters, live providers and external schedules are excluded.
- Predictions, odds, expected value, betting decisions, paper tickets, live execution and risk controls are excluded.
- Stage 3 field-correction automation and merge workflows are excluded.
- Model/ML features, backtests and training are excluded.

Every batch below must be reviewed for scope drift. No batch may introduce a future-stage feature to make the remediation appear complete.

## 11. Implementation batch sequence

### Batch R0 — Baseline and backup

- create/verify backup and isolated restore
- add remediation migration/test database plan
- establish current-state inventory
- no canonical data changes

### Batch R1 — Data model migration

- add period, provenance, source, import-item, reconciliation and correction structures
- add DB constraints/triggers if required
- migrate in isolated copy
- verify upgrade and forward-repair behavior

### Batch R2 — Raw receipt remediation

- implement atomic durable storage and read-back verification
- preserve contract-invalid raw bytes
- add orphan manifest/reconciliation
- compensate database failure after file publish

### Batch R3 — Import staging/quarantine

- replace envelope-only validation with per-record outcomes
- implement JSON and CSV convergence
- add exact JSON Pointer quarantine
- add valid independent staging
- add player and period persistence contracts

### Batch R4 — Identity reconciliation

- implement alias/source/context resolution
- implement ambiguity/conflict reports
- require operator decision before ambiguous apply
- implement canonical source and lineage linkage

### Batch R5 — Apply transaction/concurrency

- implement operation/idempotency rows
- lock and revalidate
- implement logical-record atomic apply and rollback
- implement exact replay result semantics
- add interruption/recovery state

### Batch R6 — API and frontend

- expose staged items, quarantine, conflicts and recovery
- enforce server authorization before transaction
- surface replay/outcome and operator decisions
- preserve existing canonical browsing

### Batch R7 — Verification and documentation

- run isolated database/storage integration matrix
- run restore drill
- run complete backend/frontend checks
- update docs only with verified behavior
- produce remediation completion report and handover

Dependencies: R0 before R1; R1 before R2/R3/R4/R5; R2 and R3 feed R5; R4 gates reconciliation apply; R5 before R6; R7 after all.

Mandatory batch traceability:

| Batch | Deficiency class addressed | Acceptance evidence |
|---|---|---|
| R0 | Historical/backup uncertainty and migration risk | preflight, verified backup, isolated restore and stop-gate record |
| R1 | Canonical constraints, period/result consistency and provenance model | isolated migration tests and database constraint matrix |
| R2 | Raw read-back, orphan and failure-compensation deficiencies | raw integrity and orphan test matrix |
| R3 | Envelope-only validation and missing independent quarantine/player/period handling | per-record staged/quarantined test matrix |
| R4 | Alias/player identity, ambiguity/conflict and source lineage deficiencies | reconciliation and operator-decision tests |
| R5 | Authorization, atomicity, concurrency, idempotency and interruption deficiencies | rollback/concurrency/replay test matrix |
| R6 | Remediation UI/API exposure | API/OpenAPI and frontend behavior tests |
| R7 | Unverified completion evidence | complete verification report, restore evidence and documentation |

## 12. Complete test matrix

### Migration and database

- upgrade isolated empty DB to head
- forward migration preserves existing Stage 2 data
- no destructive downgrade is run
- team stat rejects non-participating team
- team stat accepts only fixture participant
- direct SQL insert rejects a fixture with no participant rows
- direct SQL insert rejects a fixture with one participant or two unrelated teams
- direct SQL insert rejects missing home or missing away participant
- direct SQL insert rejects duplicate home or duplicate away participant
- direct SQL insert rejects additional/third participant teams
- direct SQL insert rejects home team differing from `fixture.home_team_id`
- direct SQL insert rejects away team differing from `fixture.away_team_id`
- direct SQL insert rejects home and away teams being the same team
- direct SQL update of fixture home team rejects unless the matching participant is updated in the same deferred transaction
- direct SQL update of fixture away team rejects unless the matching participant is updated in the same deferred transaction
- direct SQL update of participant side/team rejects mismatched or duplicate final state
- direct SQL delete of a home or away participant rejects or revalidates as incomplete
- direct SQL delete of fixture rejects only under the approved transaction/reconciliation policy and cannot leave orphan participation/game-stat rows
- direct SQL insert/update/delete of participant rows rejects out-of-transaction if deferred trigger validation sees an inconsistent final state
- service apply fixture plus both participants succeeds atomically
- service apply with missing, extra or mismatched participant rolls back fixture and all canonical writes
- service update/correction of fixture teams rolls back unless the exact participant pair is changed consistently
- service delete/cancellation handling preserves or reconciles exact participant relationships
- player stat rejects invalid fixture/team/player relationship
- every count rejects negative values
- shooting made/attempted rejects made > attempted
- player minutes rejects negative
- completed fixture cannot omit result
- non-completed fixture cannot retain result
- verified result requires evidence/lineage
- unverified result remains unverified after apply
- period count and overtime consistency
- period totals and final totals only compare when complete source periods exist
- alias/source uniqueness including NULL source identity semantics
- duplicate fixture/result/team/player identities reject
- migration rollback/forward-repair is documented and isolated

### Import parsing and quarantine

- strict valid JSON
- strict valid CSV
- contract-invalid JSON still creates raw receipt and quarantine
- contract-invalid CSV still creates raw receipt and quarantine
- valid independent records stage while invalid records quarantine
- logical fixture/result/stats apply atomically
- unknown fields reject
- missing/unsupported schema reject
- timezone-naive source/result/fixture timestamps reject
- exact JSON Pointer per field
- size and record limits reject
- unsupported media/filename reject
- malicious filename/path reject
- duplicate and conflicting record report
- player/period data persist
- missing values remain null/unavailable

### Reconciliation

- exact team alias resolves unambiguously
- same alias for two teams is ambiguous
- source-specific alias resolution
- source-free alias conflict
- player alias resolves only in valid team/context
- player alias ambiguity reports candidates
- operator approved resolution applies
- operator unresolved ambiguity leaves canonical unchanged
- no fuzzy match silently merges

### Transaction and concurrency

- exception after first canonical insert rolls back all canonical writes
- exception after audit write rolls back audit and canonical writes
- injected apply failure rolls back canonical records, staged items, audit records, lineage records and operation outcome writes
- after apply rollback, a separate transaction persists failed/interrupted state with classified error, recovery information and timestamps
- failure-state persistence failure does not emit success or claim that failure state was stored
- unresolved operations remain identifiable by durable operation key and raw receipt evidence
- raw receipt and original bytes remain intact across apply failure and failure-state write failure
- unauthorized apply performs no canonical/staging/audit write
- missing secret performs no canonical/staging/audit write
- invalid secret performs no canonical/staging/audit write
- two concurrent applies serialize
- replay with same key returns original result/outcome
- replay with changed payload/key rejects
- first apply interrupted leaves recoverable state
- retry after interruption resumes without duplicate canonical rows
- stale preview cannot bypass revalidation
- duplicate dataset receive cannot create duplicate receipt/canonical rows
- row lock/optimistic version conflict leaves canonical unchanged

### Raw storage

- exact original bytes restored unchanged
- media filename metadata preserved
- hash is recomputed after publication and matches
- byte length recomputed after publication matches
- read-back mismatch fails safely
- fsync/durability behavior verified as supported
- database receipt failure leaves orphan candidate, not silent success
- duplicate target is never overwritten
- orphan scan identifies missing DB receipt and missing file
- orphan reconciliation requires operator decision
- raw file missing after DB receipt is reported safely
- DB and raw receipt hashes cannot diverge
- API restart preserves receipt and raw read-back

### API

- stable 422 validation/receipt responses
- stable 409 conflict/replay responses
- stable 401/503 authorization responses
- apply denial before DB canonical session
- receipt readback
- staged/quarantine/conflict readback
- pagination/filter behavior
- OpenAPI contract matches frontend types
- no secret in logs/responses/audit

### Frontend

- route and canonical browsing
- loading/empty/error/partial states
- import file selection
- valid/quarantined record rendering
- ambiguity/conflict decision UI
- explicit confirmation
- replay/outcome handling
- accessibility keyboard/focus
- no secret persistence

### Runtime and operational

- isolated Compose project/test database/test storage only
- no working database used for destructive tests
- no old project containers/volumes used
- no working raw volume used for destructive tests
- API/worker restart recovery
- database outage leaves no false applied state
- storage outage leaves no false canonical state
- restore drill from backup
- migration and constraint suite against restored copy

## 13. Acceptance criteria

Stage 2 remediation is accepted only when:

- working database and raw volume have verified pre-remediation backups and isolated restore evidence;
- no working database mutation or destructive test occurred during planning;
- a forward-only Alembic remediation migration upgrades in the isolated test/restore copies and working database; downgrade testing is isolated-only and no downgrade is run against the working database;
- every team/player relationship is DB-enforced;
- exactly one home and one away fixture participant exist and exactly match `fixture.home_team_id` and `fixture.away_team_id`, with no extra team, under insert/update/delete direct SQL and service tests;
- every relevant statistical value is non-negative and shooting relationships are consistent;
- fixture/result/status/verification/period consistency is DB-enforced;
- valid independent records can stage and invalid records quarantine;
- team/player aliases and ambiguity/conflicts require and record appropriate operator decisions;
- period/overtime values persist and reconcile;
- complete source/publication/retrieval/import/result lineage is queryable;
- raw bytes are preserved and read-back hash/length verification passes;
- database failure after file storage is detected and recoverable through orphan reconciliation;
- apply authorization is enforced before canonical or staging modification;
- failed/unauthorized operations leave canonical data unchanged;
- apply failures roll back canonical/staging/audit/lineage/outcome writes, preserve the immutable raw receipt, and use a separate transaction only to persist or expose unresolved failure/recovery state;
- concurrent apply, retry, replay and interruption recovery have passing isolated tests;
- API and frontend expose the full state without secret persistence or silent merge;
- all backend/frontend/migration/storage/restore checks pass and are documented;
- owner and ChatGPT approve the remediation report.

## 14. Affected files and modules

Likely affected implementation:

- `apps/api/alembic/versions/20261208_0002_vision_data_core.py` remains historical; a new forward migration is likely required.
- `apps/api/src/nexus/souls/vision/models.py`
- `apps/api/src/nexus/souls/vision/contracts.py`
- `apps/api/src/nexus/souls/vision/service.py`
- `apps/api/src/nexus/souls/vision/storage.py`
- `apps/api/src/nexus/souls/vision/api.py`
- `apps/api/src/nexus/souls/vision/auth.py`
- `apps/api/tests/test_vision.py`
- additional isolated PostgreSQL and storage test fixtures/files
- `apps/web/src/souls/vision/VisionDataWorkspace.tsx`
- `apps/web/src/shared/api/visionApi.ts`
- Compose/test configuration and `.env.example` only as required and approved

Likely documentation:

- `docs/04_DATABASE.md`
- `docs/05_API.md`
- `docs/11_AUTHENTICATION_SECURITY.md`
- `docs/14_TESTING_QA.md`
- `docs/intelligence/DATA_CONTRACTS_AND_INGESTION.md`
- `docs/intelligence/JSON_CONTRACT_EXAMPLES.md`
- `docs/intelligence/STATISTICAL_FEATURE_CATALOG.md`
- `docs/intelligence/MATCH_LIFECYCLE_AND_RECONCILIATION.md`
- `docs/operations/DATA_INTEGRITY_AND_TRANSACTIONS.md`
- `docs/operations/BACKUP_AND_RESTORE.md`
- `docs/operations/DURABLE_WORKFLOWS_AND_RESUMPTION.md`
- `docs/08_PROJECT_IMPLEMENTATION.md`
- `docs/implementation/API_REFERENCE.md`
- `docs/implementation/BACKEND_MODULE_MAP.md`
- `docs/implementation/DATABASE_REFERENCE.md`
- `docs/implementation/VERIFIED_RUNBOOK.md`
- `docs/tracking/CURRENT_STAGE.md`
- `docs/tracking/BUILD_TRACKER.md`
- `docs/tracking/CHANGELOG.md`
- `docs/tracking/KNOWN_ISSUES.md`
- `docs/tracking/CAPABILITY_REGISTER.md`
- `docs/tracking/DECISION_LOG.md` only for approved decisions
- `docs/tracking/stage-reports/`
- `docs/tracking/handovers/`
- `docs/tracking/IMPLEMENTATION_PLAN.md` will be replaced at implementation start or closeout only after authorization, preserving the native plan unchanged.

## 15. Risks and recovery

- Unknown historical data loss: cannot be repaired without evidence. Quarantine and report only.
- Backup failure: stop before migration and retain working database unchanged.
- Restore failure: do not improvise with the working database or raw volume.
- Legacy canonical data violates newly introduced constraints: stop migration and require approved repair/reconciliation; do not guess facts.
- Ambiguous aliases: require operator decision; never fuzzy merge silently.
- Raw/orphan mismatch: freeze affected import and expose reconciliation state.
- Database/storage split-brain: compensate and preserve both stores, then reconcile.
- Concurrent apply: serialize by operation key/import row and verify exact outcome.
- Authorization regression: deny all canonical/staging mutation on missing or invalid capability.
- Migration interruption: keep migration transaction and isolated state recoverable; never use base downgrade.
- Docker resource confusion: verify project/volume/container names and never operate on old BlvcEnterprise resources.

## 16. Cleanup requirements

No cleanup is required or authorized during this planning phase.

At remediation closeout, cleanup only if owner-authorized rules identify it:

- remove only isolated test containers/databases/test volumes created for this work;
- remove targeted temporary test files and restore copies;
- preserve backups, checksums, reports, migration evidence and accepted stage artifacts;
- do not delete working Nexus raw files, database data or old application resources;
- do not run global Docker prune, volume prune or unrelated container cleanup.

## 17. Implementation boundaries

- Complete all approved remediation batches sequentially. Do not request routine batch-by-batch approval between independently planned batches.
- Stop for a genuine blocker, safety/integrity issue, architectural conflict, failed backup/restore gate or material owner decision.
- Do not introduce predictions, odds, EV, betting, live providers or Stage 3 behavior.
- Do not run Git commands during planning or implementation unless an explicit later owner request authorizes a Git operation.
- Do not modify the native VS Code/Copilot plan file or its containing directory after this reviewed plan is returned.
- Repository implementation plan copy changes, source edits, migrations and tracking updates remain subject to later implementation authorization and must not occur in this planning turn.

## 18. Planning sign-off

Implementation must remain blocked until:

- owner approves this remediation scope;
- ChatGPT approves the plan;
- no unapproved migration, source edit or data cleanup has occurred.
