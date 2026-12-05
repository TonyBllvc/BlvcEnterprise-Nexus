# Database architecture and integrity requirements

## 1. Database choice

PostgreSQL is the authoritative database. Initial Docker baseline: PostgreSQL 18.x, with a documented compatibility review before considering 19.x. Use a distinct Nexus database, credentials, volume and network. Never reuse the old application's database or volumes.

## 2. Persistence layers

- Pydantic: input/output contracts and import validation.
- SQLAlchemy: typed persistence models and query/transaction logic.
- PostgreSQL: final enforcement of relational and value invariants.
- Domain services: business rules and orchestration.

Do not expose ORM models directly as API contracts. Use UUID primary keys for core domain entities and preserve external provider IDs separately.

## 3. Core BLVCVision entities (planned)

Competition/league, season, team, player, fixture, team-game statistics, player-game statistics, season aggregates, player availability, roster membership/movement, coaching changes, data source, research dataset, dataset snapshot, import job/error, bookmaker, market, market selection, odds snapshot, feature snapshot, prediction run, model prediction, final forecast, betting decision, paper ticket/selection, live ticket reference (future guarded capability), game-state snapshot, result record, settlement, post-match review, evaluation result, training dataset/version, experiment, model version and artifact reference.

## 4. Integrity rules

- Every fact has source/provenance and relevant time fields where applicable.
- Fixture teams must be distinct and belong to the intended competition context.
- Completed fixtures require verified/qualified result status; do not infer results from schedule time.
- Scores, minutes, counts and line values must satisfy domain ranges.
- Probabilities are within [0, 1]; market probabilities and model probabilities remain distinct.
- Decimal odds and monetary amounts use exact decimal/numeric representations, not binary float.
- Foreign keys, unique constraints and check constraints enforce core invariants.
- Prediction snapshots are immutable; corrections create traceable revisions, not silent overwrites.
- Odds snapshots are append-only observations with capture timestamps.
- User action, model recommendation, match result, selection settlement and ticket settlement are separate records.
- Dataset correction is staged and reviewed; invalid fields are quarantined.

## 5. Transaction policy

Use SQLAlchemy transaction context managers (`Session.begin()` / `AsyncSession.begin()` if async DB access is explicitly justified). A transaction commits only when the whole unit succeeds; exceptions trigger rollback. Define transaction boundaries at application-service/use-case level, not per arbitrary repository call.

Use row locks/optimistic version checks for settlement and concurrent updates. Use idempotency keys for import, settlement and external submission workflows. Use a transactional outbox for reliable post-commit queue/event publication because PostgreSQL and Redis do not share one atomic transaction.

## 6. Migration safety

Alembic migrations must be reviewed, tested against a disposable copy/test database and have a documented rollback/forward-repair strategy. Never auto-run an unreviewed destructive migration on startup. Back up before risky schema changes. Production-like data migration is never an AI agent's autonomous experiment.

## 7. Storage

Large raw JSON/CSV/Parquet datasets, model artifacts and generated reports should use managed filesystem paths or an object-storage abstraction; persist metadata, hashes, ownership and references in PostgreSQL. The local implementation may use Docker volumes/bind-mounted data folders, with backup procedures.
