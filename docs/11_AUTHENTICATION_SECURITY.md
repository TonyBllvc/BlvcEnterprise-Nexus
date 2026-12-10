# Authentication, security and execution safety

## 1. Initial access model

Private local operator environment. One primary owner/operator initially. No public signup. Do not confuse local-only operation with permission to expose services to a network. Bind ports to localhost unless an explicit LAN requirement is approved.

## 2. Authentication and sessions

Use a standard, reviewed authentication design: secure password hashing (Argon2id), session/token lifecycle, CSRF protections where cookie-based browser sessions are used, secure cookie flags, login throttling and audit events. Never store broker/bookmaker credentials in ordinary database columns or source files.

## 3. Authorization

Use explicit permissions for platform administration, soul operations, data import/apply, model promotion, risk configuration and live execution. Even with one operator, enforce server-side authorization and action policies; do not rely on hiding frontend buttons.

## 4. Secrets

Use `.env` only for local development secrets and keep it out of Git. Provide `.env.example` with names and safe placeholders only. Never put real API keys, passwords, tokens or recovery codes in documentation, prompts, logs or screenshots.

## 5. AI/LLM restrictions

LLM outputs are untrusted input. Validate structured output against strict schemas. Tool calls go through a controlled allowlist and permission checks. No unrestricted shell, arbitrary SQL, filesystem write, source-code editing, credential access, migrations, risk-limit changes or real-money execution.

## 6. Data and audit security

Preserve source provenance, raw import hashes, immutable prediction snapshots and append-only odds observations. Audit changes to settings, model promotion, settlement, corrections, approvals and operator actions. Do not silently overwrite historical financial or prediction records.

## 7. Live execution

The initial release is paper-first and does not automatically place real-money bets. Any future live path requires explicit approved adapter, preflight/dry-run, limits, duplicate-submission prevention, kill switch, audit trail and operator approval. If submission outcome is uncertain, reconcile with the external provider before retry; never blind-resubmit.

## 8. Incident response

Critical integrity/security failures trigger safe mode for affected operations. Preserve diagnostics and evidence. Automatic recovery is permitted only for documented, reversible, verified actions. Source-code changes and destructive database recovery require owner review.

## 9. Stage 2 local canonical-data apply authorization

Canonical basketball apply is protected by a backend-only local operator capability:

- Configure `NEXUS_VISION_OPERATOR_SECRET` in the backend environment, never in a `VITE_*` variable or source.
- The operator supplies the secret in the `X-Nexus-Operator-Secret` header when confirming `APPLY_CANONICAL`.
- The frontend keeps the entered secret in React memory and clears it after the apply attempt.
- The backend requires a configured secret and uses constant-time comparison before opening a canonical transaction.
- Missing or invalid authorization returns `401`/fail closed and cannot modify canonical records.
- Apply audit records retain the dataset, action, available operator identity and time, never the supplied secret.
- Preview and canonical reads remain separate and do not require the apply secret.

## 10. Stage 2 remediation protected actions

- Canonical apply, reconciliation approval/rejection and raw-orphan reconciliation require the same backend-only operator capability.
- Authorization runs before a database transaction or canonical/staging mutation.
- Missing configuration returns 503; missing or invalid credentials return 401.
- Operator identity is recorded as `local-operator`; the supplied secret is never persisted or returned.
- The frontend holds the secret in React memory and clears it after protected actions.
