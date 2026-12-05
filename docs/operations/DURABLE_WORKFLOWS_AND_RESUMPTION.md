# Durable workflows, checkpoints and resumption

PostgreSQL is the durable source of truth for jobs. Redis/Celery are execution/queue infrastructure, not the only record of work in progress.

## Job record

Persist job ID/type, owner, request configuration, state, phase, progress, checkpoint, input/output references, attempts, last heartbeat, timestamps, error classification, cancellation state and resume metadata.

## Supported workflow categories

Research, imports, field corrections, prediction batches, simulations, training/evaluation, post-match review, exports, backup and recovery tasks. Also persist draft operator configurations and unapproved import previews where they represent meaningful work.

## State model

Pending → queued → running → checkpointed/paused → completed, failed, interrupted, cancelled or awaiting-operator. Define permitted state transitions and audit them.

## Shutdown/restart

Gracefully stop accepting new work, finish short operations, checkpoint long operations, stop workers safely and preserve database state. On restart, reconcile task IDs and DB state, detect stale heartbeat, verify outputs and resume from the latest valid checkpoint. Do not assume a task executed exactly once.

## Idempotency

Each step must be retry-safe or have a reconciliation procedure. Use unique operation keys and transaction boundaries. External actions with uncertain outcome require status reconciliation before retry. Never automatically duplicate a bookmaker submission.

## User controls

Show active, paused, interrupted, failed and completed jobs after login/restart. Permit resume, retry, cancel or discard only when the workflow allows it. Explain consequences before discarding staged data or a long experiment.
