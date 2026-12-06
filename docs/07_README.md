# Documentation index and reading guide

This folder is the project's maintained source of truth. Keep documents focused; use links rather than copying the same specification into several files.

## The 15 principal documents

| # | Document | Purpose |
|---|---|---|
| 01 | [PRD](01_PRD.md) | Product vision, scope, requirements and exclusions |
| 02 | [DESIGN](02_DESIGN.md) | Brand, UI/UX, theme, layout, sound and custom UI standards |
| 03 | [ARCHITECTURE](03_ARCHITECTURE.md) | Platform, soul boundaries, services and deployment shape |
| 04 | [DATABASE](04_DATABASE.md) | Data ownership, integrity, transactions and persistence principles |
| 05 | [API](05_API.md) | API contracts, versioning and service boundaries |
| 06 | [AGENTS](06_AGENTS.md) | Rules for VS Code and future coding agents |
| 07 | [README](07_README.md) | This navigation guide |
| 08 | [PROJECT IMPLEMENTATION](08_PROJECT_IMPLEMENTATION.md) | Agent-maintained record of what was actually built |
| 09 | [SETUP](09_SETUP.md) | Preflight and setup plan; actual runbook is written after verified setup |
| 10 | [FEATURE DEVELOPMENT](10_FEATURE_DEVELOPMENT.md) | Staged delivery plan and feature acceptance rules |
| 11 | [AUTHENTICATION & SECURITY](11_AUTHENTICATION_SECURITY.md) | Local operator access, secrets and authorization boundaries |
| 12 | [MCP CONNECTION](12_MCP_CONNECTION.md) | Optional future tool connectivity; not a build dependency |
| 13 | [INTEGRATIONS](13_INTEGRATIONS.md) | Data sources, bookmaker, LLM and provider adapters |
| 14 | [TESTING & QA](14_TESTING_QA.md) | Test strategy and release gates |
| 15 | [DEBUGGING](15_DEBUGGING.md) | Incident triage, diagnosis and recovery approach |

## Detailed design references

- `design/BRAND_GUIDELINES.md`
- `design/BRAND_ASSET_MANIFEST.md`
- `design/THEME_AND_BRANDING_CONFIGURATION.md`
- `design/LAYOUT_AND_NAVIGATION.md`
- `design/BLVC_UI_COMPONENTS.md`
- `design/BLVC_CHARTS.md`
- `design/BLVC_MOTION.md`
- `design/SOUND_AND_NOTIFICATION_DESIGN.md`
- `design/HELP_MANUAL_AND_DYNAMIC_FAQ.md`

## Intelligence and BLVCVision references

- `intelligence/COURTVISION_ARCHITECTURE.md`
- `intelligence/DATA_CONTRACTS_AND_INGESTION.md`
- `intelligence/RESEARCH_AUTOMATION.md`
- `intelligence/MATCH_LIFECYCLE_AND_RECONCILIATION.md`
- `intelligence/PREDICTION_AND_MODELING.md`
- `intelligence/CONTINUOUS_LEARNING.md`
- `intelligence/MODEL_GOVERNANCE_AND_EXPLAINABILITY.md`
- `intelligence/LOCAL_LLM_AND_KNOWLEDGE.md`
- `intelligence/JSON_CONTRACT_EXAMPLES.md`
- `intelligence/STATISTICAL_FEATURE_CATALOG.md`
- `intelligence/BETTING_MARKETS_AND_RISK.md`

## Operations and platform references

- `operations/OPERATIONAL_INTELLIGENCE_AND_RECOVERY.md`
- `operations/DURABLE_WORKFLOWS_AND_RESUMPTION.md`
- `operations/DATA_INTEGRITY_AND_TRANSACTIONS.md`
- `operations/AUTONOMY_AND_OPERATOR_CONTROL.md`
- `operations/DEPLOYMENT_AND_DOCKER.md`
- `operations/BACKUP_AND_RESTORE.md`
- `operations/RESOURCE_MANAGEMENT.md`
- `operations/SOUL_REGISTRY_AND_EXTENSION_CONTRACT.md`
- `operations/FUTURE_COMMERCIALIZATION.md`

## Implementation references (maintained by the coding agent after verification)

- `implementation/BACKEND_MODULE_MAP.md`
- `implementation/FRONTEND_MODULE_MAP.md`
- `implementation/DATABASE_REFERENCE.md`
- `implementation/API_REFERENCE.md`
- `implementation/DEPENDENCY_REGISTER.md`
- `implementation/VERIFIED_RUNBOOK.md`

## Tracking and handover

See `tracking/` for the tracker, current stage, decision log, changelog, known issues, capability register, stage report template and handover templates.

Temporary implementation-plan workflow:

- Every development stage begins in a new VS Code AI agent chat session.
- The agent maintains its native `plan.md` in that session and creates a complete synchronized copy at `tracking/IMPLEMENTATION_PLAN.md`.
- `IMPLEMENTATION_PLAN.md` is replaced, never appended, and contains only the current stage plan.
- Stage reports and handovers remain historical records.

## Document lifecycle

1. Planning specifications are authored before code.
2. Implementation references begin as clearly labelled templates.
3. The coding agent records actual behaviour only after code exists and tests pass.
4. The owner reviews a stage report and accepts or returns the stage for correction.
5. Only accepted work is marked complete.
6. Every material architectural change is recorded in `tracking/DECISION_LOG.md` and reflected in affected documents.
