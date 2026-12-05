# Operational intelligence, resilience and controlled self-healing

## Objective

The platform should understand and report the state of its own components, isolate non-critical failures, continue unaffected safe work, recover recognized faults and stop affected operations when continuing could corrupt data or create financial/security risk. This is operational observability and automation, not consciousness or unrestricted self-modifying AI.

## Monitoring domains

API, PostgreSQL, Redis, workers/queues, scheduler, filesystem/storage, external providers, import pipeline, model availability, model registry, LLM provider, active jobs, prediction quality and data freshness. Use health checks, structured logs, metrics, traces and incident records.

## Operating states

- HEALTHY: required dependencies and invariants pass.
- DEGRADED: non-critical component/source unavailable; unaffected features continue with explicit limitations.
- SAFE MODE: critical integrity/security/settlement risk; block affected writes, predictions or betting decisions; allow safe diagnostics where possible.
- RECOVERY: controlled repair and verification in progress.

States may be module-specific; a failed news provider should not globally mark the database unhealthy.

## Recovery levels

1. Safe automatic: bounded retry/backoff, reconnect, refresh disposable cache, restart supervised worker, requeue idempotent task.
2. Controlled known repair: regenerate derived features from verified raw sources, reconcile known interrupted import, reload verified model artifact.
3. Operator intervention: unknown code defects, database corruption, schema/migration failure, security incidents, settlement discrepancies and uncertain live submission.

## Self-repair controls

Every repair has a known failure signature, documented action, preconditions, idempotency assessment, audit entry, verification test and rollback/escalation path. Restart alone is not proof of repair. If verification fails, remain degraded/safe and notify the operator.

## Shutdown/startup

Graceful shutdown asks workers to finish/checkpoint where possible. Persist job state in PostgreSQL. On startup, inspect incomplete jobs and heartbeats, verify saved outputs, then resume only safe/idempotent work. Do not auto-repeat uncertain live-money actions.

## Notifications

Incident notice includes severity, time, affected module, symptoms, likely cause, verified impact, system action, recovery result, remaining block and recommended operator action. Sound is optional/off by default; visual/in-app history remains authoritative.

## Prohibited

No autonomous source-code editing/deployment, destructive DB repair, unreviewed migration, credential exposure, risk-limit changes or financial execution.
