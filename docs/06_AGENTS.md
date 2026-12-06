# AI coding agent instructions — mandatory

This document governs VS Code agents and any future coding agent working on BlvcEnterprise Nexus.

## 1. First actions for every new agent session

1. Read root `README.md`.
2. Read `docs/06_AGENTS.md` (this file).
3. Read `docs/tracking/CURRENT_STAGE.md` and `docs/tracking/BUILD_TRACKER.md`.
4. Read the active stage prompt and acceptance criteria.
5. Read all linked specifications for the active work.
6. Inspect the existing Nexus code before editing it.
7. Report understanding, scope, risks and files likely to change before substantial implementation.

### Mandatory fresh session for every development stage

Every development stage must begin in a completely new VS Code AI agent chat session.

The new session must not depend on the previous session's memory or native plan location. It must read:

1. `README.md`
2. `docs/06_AGENTS.md`
3. `docs/tracking/CURRENT_STAGE.md`
4. `docs/tracking/BUILD_TRACKER.md`
5. The latest completed stage handover
6. The relevant specifications and decision records
7. The current stage requirements

The new session must inspect the actual repository and create/manage its own native `plan.md` in that session's normal location. It must create a complete, synchronized temporary review copy at `docs/tracking/IMPLEMENTATION_PLAN.md`.

The native VS Code plan is the working plan and must not be moved, renamed or replaced by the repository copy. `docs/tracking/IMPLEMENTATION_PLAN.md` contains only the current stage plan:

- Revise it by replacing, not appending.
- A new stage session replaces it with the complete new-stage plan.
- Completed stage reports and handovers remain historical records.
- Never preserve old implementation plans in this temporary file.

## 2. Project isolation

The new root is `BlvcEnterprise-Nexus`, beside the old `BlvcEnterprise` directory. Never modify, rename, delete, mount, stop, prune or reuse the old codebase, Docker project, containers, images, volumes, networks, database or Redis data. Use unique Nexus identifiers. Do not run global Docker prune commands.

## 3. Authority and conflict rules

1. The owner's explicit decisions in the current project are authoritative.
2. Approved PRD and architecture decisions govern implementation.
3. Detailed subsystem specifications govern their own subsystem.
4. Stage prompt and acceptance criteria define the current scope.
5. Implementation references describe verified code, not intended architecture.
6. If documents conflict, stop and report the conflict. Do not silently choose.
7. A newer owner-approved decision must be recorded in the decision log and propagated to affected documents.

The original CourtVision/BLVCVision requirements take precedence over redundant or conflicting football-era legacy concepts. BLVCScope is reserved for future football work; BLVCVision is basketball-only.

## 4. Non-negotiable engineering rules

- FastAPI; Pydantic contracts; SQLAlchemy; PostgreSQL; Alembic.
- Use database transactions and enforce invariants in PostgreSQL, not only in Python/UI.
- Keep domain logic independent of FastAPI, Celery and provider implementations.
- Modular monolith; no premature microservices.
- Celery + Redis for background work; PostgreSQL is the durable workflow source of truth.
- Retryable tasks must be idempotent; long tasks must checkpoint.
- Use UTC-aware timestamps and preserve source publication/retrieval times.
- Use Decimal/NUMERIC for odds and money.
- Preserve raw imports and immutable prediction/input snapshots.
- Prevent data leakage in feature generation, training and backtesting.
- LLM is optional and must never be required by the prediction path.
- No autonomous source-code self-modification, destructive migration, real-money submission or risk-limit change.
- Frontend: React/Vite/TypeScript/Tailwind; Redux Toolkit + RTK Query; native Fetch; no Axios.
- No Sass, CSS Modules, styled-components or competing styling system.
- No Recharts package; implement BLVC Charts internally.
- No Motion/Framer Motion package by default; implement BLVC Motion internally.
- Icons: Lucide and owner-provided/custom SVG only.
- Build custom BLVC UI; use accessible primitives where appropriate, not a full component library.
- Sound is off by default; use supplied original local WAV assets; no remote audio fetch.
- Keep dependencies minimal and free/open-source for the local release. Document licenses and purpose.
- Never claim a feature is complete without code and test evidence.

## 5. Current technology baseline

Use Python 3.14 in Docker initially; do not change the owner's host Python 3.15.2. Host Node 26.13.1/npm 11.20.0 are available and are not to be upgraded as part of setup. PostgreSQL 18.x is the initial container baseline, subject to official compatibility review. Ollama is an optional CPU-only Docker service; do not require NVIDIA drivers, CUDA Toolkit or GPU passthrough.

Exact package versions must be checked against official release/support information during Stage 0 and resolved into lockfiles. Do not blindly copy future-dated or unverified version numbers from an old conversation. Do not upgrade host applications or Windows drivers without explicit owner approval.

## 6. Work discipline

- One stage at a time.
- Do not implement future stages early.
- Before editing, identify the stage scope and acceptance criteria.
- Prefer small, reviewable changes.
- Do not refactor unrelated modules.
- Add/adjust tests with each behaviour change.
- Run formatter, linter, type checker, unit tests, integration tests and build checks relevant to the change.
- Report exact commands and their actual outcomes.
- If a check cannot run, say why; do not imply it passed.
- Never invent data, credentials, provider access or business rules.
- Use safe test data and test databases for destructive or settlement tests.

## 7. Documentation duties

At the end of each stage, update as applicable:
- `docs/08_PROJECT_IMPLEMENTATION.md`
- `docs/implementation/*`
- `docs/tracking/BUILD_TRACKER.md`
- `docs/tracking/CURRENT_STAGE.md`
- `docs/tracking/CHANGELOG.md`
- `docs/tracking/KNOWN_ISSUES.md`
- `docs/tracking/CAPABILITY_REGISTER.md`
- `docs/tracking/DECISION_LOG.md` if decisions changed
- stage report and handoff

Implementation documentation must reflect verified code, not planned code. Record file paths, routes, schemas, migrations, configuration keys and test evidence. Mark unverified items clearly.

## 8. Architecture change protocol

If an agreed design seems unsafe or unsuitable:
1. Stop the affected work.
2. Explain the problem and evidence.
3. Provide options and trade-offs.
4. Identify affected modules and documents.
5. Wait for the owner to approve a change.

Do not silently replace a framework, package family, database pattern or module boundary.

## 9. Completion report format

Report: objective; files created/changed; behaviour implemented; database/API changes; tests and exact results; security/integrity considerations; known issues; documentation updated; deviations; recommended next step. Request owner acceptance before starting the next stage.
