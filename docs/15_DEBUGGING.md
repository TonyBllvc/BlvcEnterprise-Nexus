# Debugging and incident handling

## 1. First response

When an issue occurs, capture: timestamp, request/job/correlation ID, affected soul/module, operation, current system state, exact error code/message, relevant logs, last successful checkpoint and whether data was committed.

Do not immediately retry an unknown financial, settlement or destructive operation.

## 2. Classify before repair

- Transient provider/network issue.
- Invalid or conflicting external data.
- Application exception/code defect.
- Database constraint/transaction issue.
- Worker/queue failure.
- Model/runtime/resource issue.
- Security or integrity incident.

## 3. Recovery policy

Apply only a documented recovery action. Confirm idempotency and side effects before retry. Verify the repair with a health/integrity test. If the cause is unknown or integrity may be affected, isolate the relevant operation and enter safe mode. Preserve logs and evidence for operator review.

## 4. Developer notification

An incident notification should state what happened, severity, affected capabilities, data/financial impact, what the system did, whether recovery succeeded, what remains blocked and the recommended operator action.

## 5. Known issues

Maintain active issues in `tracking/KNOWN_ISSUES.md` with severity, reproducibility, workaround, owner and resolution evidence. Do not hide recurring incidents by repeatedly dismissing them.
