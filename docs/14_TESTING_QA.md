# Testing and quality assurance

## 1. Quality gates

Every stage must have relevant automated tests, type/lint/build checks and documented manual verification. No stage is complete because code merely runs once on the developer's machine.

## 2. Backend

- Pytest for unit and integration tests.
- Hypothesis for mathematical/property-based invariants where useful.
- Ruff for formatting/linting.
- Pyright (or an owner-approved alternative) for static typing.
- HTTPX/TestClient for API tests.
- PostgreSQL integration tests for real constraints, transactions, locks and migrations.
- Celery task tests for retry/idempotency/checkpoint behaviour.

## 3. Frontend

- TypeScript strict checks.
- Vitest for unit tests.
- React Testing Library for interaction/accessibility behaviour.
- Playwright for browser workflows.
- ESLint and production build checks.
- Theme/component tests across platform and soul contexts.

## 4. Critical data/transaction tests

- Exception inside a transaction rolls back all intended writes.
- Unique/FK/check constraints reject invalid records.
- Concurrent settlement cannot double-settle.
- Idempotent retry does not duplicate imports, predictions or tickets.
- Outbox event is not lost between DB commit and queue publish.
- Correction only changes the approved field/record and preserves audit history.
- Prediction input snapshot remains immutable.

## 5. Basketball/model tests

- No feature uses information published after the forecast cutoff.
- Train/test splits are chronological.
- Baselines are compared with ML and neural models.
- Probability calibration and proper scoring rules are reported.
- Push/void/OT market settlement rules are tested explicitly.
- Accumulator correlation is not ignored.
- NO BET is tested when odds, edge, data quality or uncertainty fail criteria.
- Backtests account for actual obtainable odds and documented limitations.

## 6. Operational tests

Simulate provider outage, worker crash, Redis outage, database outage, invalid import, interrupted job, disk pressure and failed recovery. Verify graceful degradation or safe mode according to severity. Test backup restoration, not just backup creation.

## 7. Completion evidence

Record exact commands, test counts, pass/fail, environment and known limitations. Never report skipped/unavailable tests as passed. The owner reviews stage reports before acceptance.

## 8. Stage 2 remediation evidence

- Isolated PostgreSQL constraint matrix: 42 passed.
- Storage/API integration matrix: 13 passed.
- Staging/contract matrix: 17 passed.
- Reconciliation matrix: 5 passed.
- Apply transaction/concurrency matrix: 6 passed.
- Full backend suite: 76 passed.
- Frontend tests: 2 passed.
- Ruff, compileall, TypeScript, ESLint and production build passed.
- R0 backup/independent checksum/isolated restore passed.
- R7 isolated restore from the R0 dump and full-suite rerun passed.
- Working database forward migration reached `20261210_0003 (head)`; no working-database downgrade was run.
