# Autonomy and developer-operator control

## Autonomy levels

- Supervised: propose an action and await approval.
- Guarded autonomy: perform explicitly allowed low-risk tasks within configured limits.
- Extended autonomy: additional pre-authorized operations with audit, resource budgets and kill/disable controls.

Default to guarded autonomy only for safe tasks: data refresh, bounded retries, integrity scans, derived-data regeneration, simulations and candidate training experiments. Model promotion, destructive repairs, code changes, security changes, risk-limit changes and real-money operations require explicit approval.

## Operator control

Owner can inspect system state, stop/start automation, disable a provider/model, set resource limits, pause jobs, manage notification preferences and review recommendations. Critical operations must have a clear confirmation and audit record.

## System Advisor

Provide proactive, evidence-backed recommendations. Every recommendation includes observation, evidence/source, impact, confidence/uncertainty, recommended action, authorization class, expected result and alternatives. Do not present LLM speculation as verified system fact.

## Developer notification

Code-level exceptions and repeated failures should create an incident with correlation ID, sanitized traceback/log reference, affected version/module, reproduction details and suggested next action. Never include secrets.
