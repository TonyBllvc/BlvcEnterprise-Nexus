# Data integrity and transaction policy

## Principle

Database correctness is enforced at multiple layers: PostgreSQL constraints, SQLAlchemy transaction/service boundaries, Pydantic validation, domain rules and tests. Frontend validation is only a usability layer.

## Transaction pattern

Use SQLAlchemy `Session.begin()` or `AsyncSession.begin()` context managers at application-service/use-case boundaries. Successful exit commits. An exception escaping the block triggers rollback. Keep transaction scopes short; never hold DB transactions open while calling slow external APIs or running model training.

## Database protections

Foreign keys, unique/check/not-null constraints, indexes, numeric/decimal data types, optimistic version fields and row locks where concurrency matters. Use Alembic migrations with review/test gates.

## High-risk workflows

- Prediction run: persist immutable input snapshot, model references and outputs consistently.
- Import: preserve raw intake; stage; validate; apply canonical changes transactionally.
- Settlement: lock/check current state; idempotency key; one valid transition; immutable audit record.
- Correction: verify dataset/record/field identity; apply approved corrected value with revision history.
- Outbox: write event in same transaction as domain change; publish after commit; consumer is idempotent.

## External side effects

A database transaction cannot roll back Redis messages, HTTP calls or bookmaker actions. Use outbox/inbox patterns, idempotency and reconciliation. Do not claim global atomicity across independent systems.

## Numeric correctness

Use Python Decimal and PostgreSQL NUMERIC for odds, stakes and settlement amounts. Explicitly define rounding and currency rules. Do not use float for money.

## Critical failure

On unknown integrity violation, freeze affected writes/settlement and enter safe mode. Preserve evidence, backup/restore only through verified procedures and require operator approval for destructive repair.

## Stage 2 remediation transaction behavior

- Apply uses a PostgreSQL advisory lock per operation key and a single SQLAlchemy transaction.
- Raw receipt hash/length, staged items, identity decisions and canonical candidates are revalidated inside the transaction.
- Canonical facts, revisions, lineage, item state, audit and operation outcome commit together.
- Any exception before commit rolls back the complete apply unit.
- A separate transaction records failed/interrupted state and recovery evidence only after rollback.
- Failure-state persistence failure is surfaced as recovery-required and does not claim successful apply.
- Exact replay returns the original successful operation result; changed operation keys/payload fingerprints conflict.
