# Stage 2 Implementation Plan — BLVCVision Basketball Data Core

## 1. Planning state

- Project: BlvcEnterprise Nexus v2.2
- Stage: Stage 2 — BLVCVision basketball data core
- Planning status: complete revised plan for ChatGPT review
- Implementation status: not started and not authorized
- Stage 1 status: accepted by the owner and ChatGPT
- Stage 2 implementation: blocked until a later explicit authorization
- Architecture: modular monolith; FastAPI/Pydantic; SQLAlchemy/PostgreSQL/Alembic; Celery/Redis retained; React/Vite/TypeScript/Tailwind/Redux Toolkit/TanStack Router

This plan replaces the previous temporary Stage 1 plan in `docs/tracking/IMPLEMENTATION_PLAN.md` once implementation authorization is granted. Historical Stage 1 reports and handovers remain unchanged.

## 2. Review inputs and repository findings

Read before planning:

- `README.md`
- `docs/06_AGENTS.md`
- `docs/tracking/CURRENT_STAGE.md`
- `docs/tracking/BUILD_TRACKER.md`
- `docs/tracking/DECISION_LOG.md`
- Stage 1 completion report and handover
- `docs/01_PRD.md`
- `docs/03_ARCHITECTURE.md`
- `docs/04_DATABASE.md`
- `docs/05_API.md`
- `docs/10_FEATURE_DEVELOPMENT.md`
- `docs/11_AUTHENTICATION_SECURITY.md`
- `docs/13_INTEGRATIONS.md`
- `docs/14_TESTING_QA.md`
- `docs/intelligence/DATA_CONTRACTS_AND_INGESTION.md`
- `docs/intelligence/JSON_CONTRACT_EXAMPLES.md`
- `docs/intelligence/MATCH_LIFECYCLE_AND_RECONCILIATION.md`
- `docs/intelligence/STATISTICAL_FEATURE_CATALOG.md`
- `docs/operations/DATA_INTEGRITY_AND_TRANSACTIONS.md`
- `docs/operations/AUTONOMY_AND_OPERATOR_CONTROL.md`
- `docs/operations/BACKUP_AND_RESTORE.md`
- actual backend, frontend, migration, lockfile and implementation/API/database reference files

Stage 1 is verified and accepted. The repository has the isolated Compose stack, baseline migration `20261206_0001`, backend/frontend shells and no future-stage basketball domain tables or endpoints.

No repository conflict or approved-architecture change was identified. One real security boundary gap is documented below: Stage 1 does not implement authentication or server-side authorization for data apply.

## 3. Dependency verification

No dependency upgrade or new direct package is assumed.

Backend lockfile `apps/api/requirements.lock.txt` confirms the Stage 1 resolved direct/transitive environment, including:

- FastAPI `0.165.2`
- Pydantic `2.14.4`
- Pydantic Settings `2.12.0`
- SQLAlchemy `2.1.10`
- Alembic `1.20.1`
- Psycopg `3.3.9`
- Celery `5.7.0`
- Redis `7.1.0`
- Uvicorn `0.41.0`
- HTTPX `0.28.1`
- Pytest `9.0.2`
- Ruff `0.15.2`

Frontend `apps/web/package.json` and `apps/web/package-lock.json` match:

- React/React DOM `19.3.1`
- Vite `8.4.1`
- TypeScript `6.0.3`
- Tailwind/Tailwind Vite plugin `4.3.5`
- Redux Toolkit `2.16.0`
- React Redux `9.3.1`
- TanStack React Router `1.171.0`
- React Hook Form `7.93.0`
- Zod `4.6.7`
- Lucide React `1.88.0`
- Vitest `4.1.12`
- Testing Library React `16.3.2`
- ESLint `9.39.4`

No package may be upgraded or added during Stage 2 unless the implementation itself fails a verified compatibility check and the owner approves a change. CSV parsing will use the Python standard library unless a manifest and compatibility review proves that a package is necessary. No pandas dependency is part of this plan.

Corrected TanStack Router authority:

- https://tanstack.com/router/latest/docs/framework/react/overview
- https://tanstack.com/router/latest/docs/framework/react/guide/navigation

## 4. Stage 2 objective

Implement the BLVCVision basketball data core for canonical competitions, seasons, teams, players, fixtures and historical results/statistics, with:

- strict versioned JSON and CSV intake
- immutable raw import receipts stored outside PostgreSQL
- original byte preservation
- source/provenance metadata
- Pydantic contract validation
- domain and PostgreSQL validation
- identity resolution and alias mapping
- duplicate detection and conflict reports
- staging/quarantine and operator preview
- transactional canonical apply
- data-quality reporting
- a focused frontend for canonical browsing and import workflows

This is a validated, reproducible basketball data foundation—not a live provider, model, odds engine or betting workflow.

## 5. Scope

### Included

1. **Contracts**
   - common import envelope
   - historical-results contract
   - canonical competition/season/team/player/fixture contracts
   - source/provenance contract
   - quality-report and quarantine contracts
   - explicit additional-property policy

2. **Data entities**
   - competition/league
   - season
   - team and team aliases
   - player and player aliases
   - fixture
   - fixture result
   - team-game statistics
   - player-game statistics
   - data source
   - raw dataset/import receipt
   - immutable raw-file storage reference
   - dataset snapshot
   - import job/items
   - quarantine items
   - apply audit/revision record

3. **Import pipeline**
   - immutable receipt before parsing
   - original file storage and SHA-256
   - strict parse and Pydantic validation
   - domain-rule validation
   - identity resolution
   - duplicate/conflict detection
   - staging/quarantine
   - read-only preview
   - operator-controlled canonical apply
   - quality summary

4. **Invariants**
   - UUID canonical IDs
   - provider/external IDs preserved separately
   - timezone-aware UTC timestamps
   - distinct fixture teams
   - competition/season/team context
   - completed fixtures require verified result evidence
   - valid range/relationship checks
   - idempotent apply
   - immutable raw lineage
   - audit/revision on canonical changes
   - no silent overwrite or delete correction

5. **API**
   - filtered/paginated canonical reads
   - source registry
   - dataset/import receipt, preview, quality and quarantine
   - explicit staged apply under `/api/v1/vision/*`
   - stable 4xx/409/422 semantics
   - server-side apply authorization

6. **Frontend**
   - data-workspace routes
   - canonical browsing/detail
   - JSON/CSV import
   - preview/quality/quarantine reporting
   - loading/empty/partial/error states
   - strict TypeScript and RTK Query contracts
   - no model, odds or betting controls

### Deferred

- live/provider/API adapters
- bookmaker/odds tables and snapshots
- LLM/provider orchestration
- dynamic research prompt generation
- Stage 3 field-correction prompts and controlled merge
- feature engineering and forecasts
- betting markets, EV, paper tickets and settlement
- provider scheduling automation
- commercial tenancy

## 6. Canonical basketball data contracts

The existing approved sources are authoritative:

- `docs/intelligence/JSON_CONTRACT_EXAMPLES.md`
- `docs/intelligence/STATISTICAL_FEATURE_CATALOG.md`
- `docs/04_DATABASE.md`
- `docs/intelligence/DATA_CONTRACTS_AND_INGESTION.md`

No new provider-specific basketball business rule will be invented. Where source coverage is incomplete, the field remains nullable/unavailable and is quarantined or marked unverified rather than guessed.

### Fixture result

Canonical fields:

- `fixture_id`, UUID foreign key
- `home_score`, non-negative integer
- `away_score`, non-negative integer
- `went_to_overtime`, boolean
- `completed_at`, timezone-aware timestamp or null
- `verification_status`
- `source_ids`
- `created_at`/`updated_at`, timezone-aware

The existing contract supports:

- `period_scores` as separate ordered arrays or period records for home and away
- regular quarter period count of four, or a source-defined period list
- overtime periods only when `went_to_overtime=true`
- no inferred overtime flag merely from scheduled time

Database and Pydantic rules:

- scores >= 0
- when period scores are supplied, each period score is non-negative
- period count for home and away must match
- overtime periods exist only for overtime fixtures
- period totals may be compared with final scores only when a contract supplies complete periods
- a completed fixture may not be silently inferred from a time cutoff
- missing period or overtime detail is explicit null/unavailable, not fabricated

### Team-game statistics

Canonical relational fields derived from approved examples and the statistical catalog:

- `fixture_id`
- `team_id`
- `field_goals_made`, integer
- `field_goals_attempted`, integer
- `three_pointers_made`, integer
- `three_pointers_attempted`, integer
- `free_throws_made`, integer
- `free_throws_attempted`, integer
- `offensive_rebounds`, integer or null
- `defensive_rebounds`, integer or null
- `total_rebounds`, integer or null
- `assists`, integer or null
- `steals`, integer or null
- `blocks`, integer or null
- `turnovers`, integer or null
- `fouls`, integer or null
- optional source/coverage metadata

Database and Pydantic rules:

- all counts >= 0
- made <= attempted for field goals, three-pointers and free throws
- offensive + defensive rebounds may equal or be reconciled with total rebounds only if the source contract supplies the three values; otherwise no derived relationship is asserted
- team-game uniqueness is `(fixture_id, team_id)`
- each team must belong to the fixture and side/home/away context
- missing statistics remain null and add a completeness/warning entry

Derived efficiency metrics remain out of Stage 2. Stage 2 stores only observed facts.

### Player-game statistics

Canonical relational fields derived from the statistical feature catalog:

- `fixture_id`
- `team_id`
- `player_id`
- `minutes`, decimal or null, in minutes, no binary float
- `points`, integer or null
- `field_goals_made/attempted`
- `three_pointers_made/attempted`
- `free_throws_made/attempted`
- `offensive_rebounds`, `defensive_rebounds`, `total_rebounds`
- `assists`, `steals`, `blocks`, `turnovers`, `fouls`
- source/coverage metadata

Rules:

- player belongs to team/fixture context
- minutes >= 0 and within the configured period/game-specific supported range; no standard minutes assumption is made for overtime
- counts >= 0
- made <= attempted for shooting fields
- uniqueness `(fixture_id, team_id, player_id)`
- position/size, usage, on/off, plus/minus and derived impact remain nullable or out-of-scope where not expressly imported
- missing and unavailable statistics are null/unavailable with source lineage; no zero is substituted

### Verification states

There are separate states:

- import/receipt state: `received`, `parsing`, `staged`, `applied`, `failed`
- record validation state: `imported`, `valid` or `staged`, `quarantined`
- canonical result verification: `unverified`, `verified`

The JSON contract's `verification_status: "verified"` remains valid. Source evidence and verification status are preserved separately. `confirmed` is not introduced unless an approved correction or later reconciliation contract adds it. It is not appropriate to represent a result as verified solely because an import was accepted.

### Canonical storage

Canonical facts use typed SQLAlchemy/PostgreSQL columns. JSONB is limited to explicit raw payload/audit/unsupported extension storage and is not a replacement for canonical fixture/statistic fields.

## 7. Immutable raw import storage

The platform storage abstraction is planned but not yet implemented. Stage 2 will add a local filesystem implementation for the existing modular-monolith architecture.

Implementation:

- add an isolated Compose named volume `nexus_raw_import_data`
- mount it on `nexus-api` at `/var/lib/nexus/raw-imports`
- no host bind mount is required for the local-first release
- do not place raw files in PostgreSQL or the source tree
- store original filename and generated storage key in PostgreSQL
- generated storage key uses a UUID and suffix, never the original filename
- use a nested UUID-safe key layout if needed
- follow existing fail-closed, no-unbounded-resource behavior

For an upload:

1. read the bytes with a size limit
2. calculate SHA-256 over the exact bytes
3. validate declared media type and filename extension
4. write atomically to the raw-import volume
5. persist the storage reference, hash, byte length and media metadata in the import transaction
6. parse a copy only after the raw receipt succeeds

Supported initial formats:

- `application/json` / `.json`
- `text/csv` / `.csv`

The plan proposes a conservative implementation default of 10 MiB per file and 10,000 records per dataset. These limits are implementation guardrails, not a claim that they are already owner-approved, and will be recorded in configuration and tests. No smaller or larger limit will be silently changed after implementation.

Retention:

- no automatic deletion of raw imports
- audit/provenance/quality history is retained
- a future retention policy requires owner approval
- backup policy covers raw volume and PostgreSQL metadata; a backup is not complete without the raw archive
- restore documentation is required if Stage 2 changes backup scope

Safe path handling:

- original filenames are metadata only
- path separators, control characters and basename tricks are rejected or stripped
- storage paths come from generated UUID keys, never operator filename strings
- direct API retrieval is not required unless a later verified contract approves it

## 8. Result verification and apply security

### Verification evidence

Preserve:

- source identity
- source URL/reference where legally available
- published/retrieved timestamps
- raw receipt/hash
- import job/dataset ID
- record-level source IDs
- verification status
- audit actor/action/time

`imported` and `validated` are pipeline states. Canonical `verification_status` remains `unverified` or `verified`. Stage 2 must not expose an unverified result as verified.

### Apply security boundary

Stage 1 has private localhost services but no authentication, authorization or server-side permission for apply.

To avoid adding a framework or silently relying on hidden frontend controls, the Stage 2 plan identifies the smallest safe solution:

- add a server-side local operator action capability for data apply
- require an explicit local operator secret/configured capability from environment configuration
- accept or reject apply based on this server-side policy before any transaction
- require an explicit apply request and confirmation in the API payload
- do not rely on a frontend button, source-IP check or hidden route
- record actor/configuration identity where available and the action/audit time
- keep preview, quarantine and canonical reads available within the existing local-only boundary

This is not a new public authentication system or framework. The exact secret mechanism is a Stage 2 pre-implementation security decision and must be implemented consistently with `.env.example` and no plaintext secret in documentation.

If the owner does not approve this smallest action-capability boundary, the plan requires a genuine blocker report and canonical apply remains disabled; the repository must not expose an unprotected apply endpoint.

The frontend must send the apply confirmation through the API but must not be the only enforcement mechanism.

## 9. Import transaction and idempotency

### Preview

- read-only
- creates no canonical row
- may create a preview report snapshot in memory or persist a non-canonical preview record
- never writes staged canonical facts merely as a side effect
- raw receipt creation occurs only when an import is submitted, not previewed from uploaded bytes

### Validation and quarantine

- JSON/CSV parsing first
- Pydantic strict validation second
- domain validation third
- identity/duplicate/conflict resolution fourth
- valid independent records stage independently
- invalid records quarantine at exact JSON Pointer field paths
- no partially applied logical fixture/result/statistics record

### Canonical apply transaction

The exact boundary is a service-level SQLAlchemy `Session.begin()` unit:

1. verify apply capability
2. load and lock the selected import/records
3. revalidate the source and dataset snapshot
4. recheck duplicate/conflict state
5. stage canonical identities and facts
6. write audit/revision records
7. mark import items applied
8. commit once

Any exception before commit triggers rollback. The raw file and raw receipt remain because they are a submitted import fact, not part of the canonical apply side effect. No external HTTP, Redis or Celery call occurs inside the database transaction.

### Idempotency and concurrency

- `dataset_id` and a configured idempotency key are stable identifiers
- repeat apply detects prior apply and returns the existing result or conflict
- unique constraints enforce provider/fixture/stat identity
- selected apply records use row locks or optimistic version checks
- concurrent apply cannot create duplicates or mix stale identities
- out-of-date preview cannot bypass revalidation
- interrupted staging/apply has a durable job/item state and predictable retry

## 10. Implementation batches

### Batch 1 — Contract and migration foundation

1. Add BLVCVision domain package structure.
2. Add strict Pydantic contracts separate from ORM models.
3. Add SQLAlchemy models and typed imports.
4. Add raw-import storage metadata tables and local storage interface.
5. Create/review Stage 2 Alembic migration.
6. Add named PostgreSQL constraints/indexes.
7. Add test database/setup fixtures.

Exit:

- migration upgrades/downgrades
- head/current verified
- invalid rows fail constraints
- contract tests cover required/typed/unknown fields
- raw storage metadata can reference exact file content

### Batch 2 — Raw import and validation pipeline

1. Implement size/media/filename validation.
2. Implement atomic raw-file receipt and SHA-256.
3. Implement JSON/CSV parsing.
4. Implement strict envelope and historical contract validation.
5. Implement source lineage/snapshot creation.
6. Implement quality report and exact quarantine JSON Pointers.
7. Implement valid independent staging and logical-record rejection.

Exit:

- original JSON/CSV bytes can be restored/read by storage key
- one valid preview succeeds read-only
- partial data separates valid and quarantined records
- malformed input leaves no canonical data

### Batch 3 — Identity and canonical reconciliation

1. Resolve competition/season.
2. Resolve team/player aliases.
3. Resolve fixture identity.
4. Apply fixture/result/team/player stats in a transaction.
5. Verify evidence and verification status.
6. Add duplicate/conflict/alias reports.
7. Implement apply audit and revision records.

Exit:

- aliases resolve safely
- conflicts are reported
- no fuzzy merge is silent
- fixture/result/stat constraints pass
- missing stats remain explicit null/unavailable

### Batch 4 — API

1. Register vision routers.
2. Add paginated canonical reads.
3. Add receipt/preview/quality/quarantine endpoints.
4. Add explicit apply endpoint with server-side capability.
5. Add Pydantic response models and stable status behavior.
6. Add API/OpenAPI tests.

Exit:

- endpoint contracts pass
- preview is read-only
- apply replay/conflict is safe
- ORM entities are not exposed
- apply is blocked without server capability

### Batch 5 — Frontend data workspace

1. Add canonical browsing and import routes.
2. Add strict TypeScript API types/RTK Query endpoints.
3. Add existing-BLVC-UI list/detail panels.
4. Add JSON/CSV import controls.
5. Render preview, quality, quarantine and apply confirmation.
6. Add loading/empty/partial/error states.
7. Add interaction/accessibility tests.

Exit:

- route/typecheck/lint/test/build pass
- apply requires explicit confirmation and server enforcement
- quarantine field paths are readable
- no future-stage controls appear

### Batch 6 — Integration verification and documentation

1. Run migration downgrade/upgrade and constraint tests.
2. Run backend unit/integration/API tests and Ruff/static checks.
3. Run frontend unit/interaction tests/typecheck/lint/build.
4. Run Compose startup, storage and HTTP smoke checks.
5. Update implementation and tracking docs with verified evidence.
6. Produce Stage 2 completion report and handover.

## 11. Test matrix

Contract:

- missing/unsupported schema
- required dataset fields
- timezone-naive timestamps
- unknown properties
- enum and range behavior
- fixture period/final score consistency
- team/player shooting made<=attempted
- missing vs unavailable values
- logical-record atomicity

Database:

- migration upgrade/downgrade/base/head
- FK/unique/check constraints
- fixture team/context
- completed result verification
- one result per fixture
- team/player/game-stat uniqueness
- aliases/conflicts
- idempotency
- apply rollback
- concurrent apply

Import:

- valid/minimal historical JSON
- valid CSV
- malformed JSON/CSV
- unsupported media/extension
- size limit
- exact filename/byte preservation
- SHA-256 match
- source timestamps
- quarantine JSON Pointer
- duplicate retry
- conflict no silent merge
- quoted CSV fields
- interrupted apply/staging

API:

- canonical pagination/filter/detail
- stable status codes
- read-only preview
- apply capability denied/success/repeat/conflict
- quarantine report
- OpenAPI

Frontend:

- route rendering
- loading/error/empty/partial
- file selection/request shape
- explicit apply confirmation
- quarantine fields
- filters/pagination
- responsive/accessibility behavior

Runtime:

- clean Compose config/build/start
- migration before API
- raw volume present and retained across API restart
- PostgreSQL constraints
- health behavior
- no extra host port
- no old-project resource changed

## 12. Acceptance criteria

Stage 2 passes only if all are true:

1. migration upgrades/downgrades in isolated Nexus PostgreSQL
2. canonical competition/season/team/player/fixture records have typed API contracts
3. JSON and CSV historical data import through strict sample files
4. original JSON/CSV bytes are retained in the Stage 2 raw storage and SHA-256 match
5. source/publication/retrieval and `data_as_of` lineage remain queryable
6. valid records stage while invalid records quarantine without partial logical-record apply
7. duplicate replay is idempotent and constrained
8. identity conflicts are reported and not silently merged
9. fixture, result and team/player stat ranges/relationships pass DB/service tests
10. missing/unavailable statistics remain explicit null/unavailable
11. quality reports show completeness, errors, warnings and counts
12. preview and apply are separate; apply is server-authorized and audit recorded
13. frontend browse/import/preview/quarantine/apply confirmation flows pass tests/build
14. backend tests/Ruff/static checks and frontend checks pass
15. Compose and raw-volume HTTP smoke checks pass
16. no old BlvcEnterprise resource changed
17. documentation reflects only implemented/verified behavior
18. owner and ChatGPT accept Stage 2

## 13. Dependencies and sequencing

Dependencies:

- accepted Stage 1 shell
- PostgreSQL/Alembic/SQLAlchemy baseline
- FastAPI/Pydantic
- React/RTK Query/TanStack Router
- Compose isolation
- locked direct/transitive package versions
- raw-storage and apply-security decisions

Sequence:

1. contracts/migration/storage
2. raw receipt/parse/validate/quarantine
3. identity/canonical apply/audit
4. API and server-side apply capability
5. frontend
6. integration verification
7. docs/report/handover

No provider adapter or Stage 3 correction behavior precedes this sequence.

## 14. Authoritative dependency sources

- Pydantic strict mode: https://docs.pydantic.dev/latest/concepts/strict_mode/
- SQLAlchemy sessions: https://docs.sqlalchemy.org/en/20/orm/session_basics.html
- Alembic tutorial: https://alembic.sqlalchemy.org/en/latest/tutorial.html
- PostgreSQL constraints: https://www.postgresql.org/docs/current/ddl-constraints.html
- TanStack Router navigation: https://tanstack.com/router/latest/docs/framework/react/guide/navigation

Repository owner decisions and approved documents remain authoritative.

## 15. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Ambiguous team/player identity | external-ID context, aliases, conflicts, no fuzzy silent merge |
| Partial apply | logical-record staging and one service transaction |
| Retry duplicates | idempotency/dataset keys and unique constraints |
| Coercion corruption | strict Pydantic and PostgreSQL checks |
| Timezone ambiguity | timezone-aware ISO-8601 and UTC storage |
| Scheduled time mistaken for completion | verified status and result evidence required |
| Missing canonical stats | explicit null/unavailable plus quality warning |
| Score/period inconsistency | complete-period validation and non-negative checks |
| Raw file loss | named volume, DB metadata, hash and backup coverage |
| Unsafe filename/path | generated UUID keys and no original filename in filesystem paths |
| Unprotected apply | server-side local operator capability and explicit confirmation |
| Concurrent apply | locks/idempotency/unique constraints |
| Provider licensing confusion | no provider adapter in Stage 2 |
| Stage 3 scope creep | explicit excluded scope |

## 16. Documentation requirements

On implementation:

- `docs/08_PROJECT_IMPLEMENTATION.md`
- backend/frontend/database/API/runbook module references
- applicable data-contract/JSON/statistical specs
- `docs/tracking/CURRENT_STAGE.md`
- `docs/tracking/BUILD_TRACKER.md`
- `docs/tracking/CHANGELOG.md`
- capability/known-issues records
- `docs/tracking/DECISION_LOG.md` only for approved decision changes
- Stage 2 completion report
- Stage 2 handover

Documentation includes only implemented and verified behavior.

Repository plan-copy workflow after approval:

- replace `docs/tracking/IMPLEMENTATION_PLAN.md`
- do not append/retain the old Stage 1 plan in that temporary file
- do not move/delete/rename the native plan
- update Stage 1 acceptance and Stage 2 planning status in tracking

## 17. Cleanup assessment

The planning inspection found no identified temporary/intermediate Stage 1 implementation artifacts in `node_modules`, `dist`, temp/cache, backup or log patterns. Stage 1 source, tests, migration, lockfiles, reports and handovers are required evidence and must not be deleted.

No cleanup will be performed in planning or implementation unless owner-authorized close-out rules identify it after verification.

## 18. ChatGPT review checklist

Before implementation authorization, verify:

- actual lockfile versions match the plan
- TanStack Router reference is corrected
- canonical field definitions match existing specifications
- raw storage behavior preserves original bytes
- preview/apply/idempotency/concurrency requirements are complete
- verification evidence/status is distinguished from pipeline state
- apply has a server-side local operator capability
- provider adapters and Stage 3 correction behavior remain excluded
- no package/UI/architecture change is silently introduced
