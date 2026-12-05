# Feature development roadmap

Build in accepted stages. Operational integrity, logging and recovery foundations are implemented early, not postponed until the end. BLVCVision is the only active soul in this roadmap.

## Stage 0 — Planning, dependency and environment verification

- Owner approves documentation baseline.
- Verify host versions without upgrading them.
- Confirm target directory and old-project isolation.
- Resolve stable compatible package versions; create lockfiles only during setup.
- Verify Docker/WSL health and available disk/RAM.
- Decide CPU-only Ollama container details; do not configure GPU.

**Exit:** owner accepts setup plan and environment preflight.

## Stage 1 — Nexus shell and platform essentials

- New isolated repository/project and Docker Compose environment.
- React/Vite/TypeScript/Tailwind shell and FastAPI service.
- Five-soul registry and Coming Soon views.
- Central theme/brand asset registry.
- Platform settings and custom BLVC UI foundations.
- Authentication/operator access.
- PostgreSQL schema/migration baseline and transaction policy.
- Structured logging, health checks, durable job registry skeleton, notifications and sound preferences.

**Exit:** clean start/stop, health checks, test database integrity and shell smoke tests.

## Stage 2 — BLVCVision basketball data core

- Leagues, seasons, teams, players, fixtures and identity mapping.
- Historical result/statistics contracts and imports.
- Source/provenance model and immutable raw submissions.
- Validation, deduplication, conflict detection and staging/quarantine.

**Exit:** validated sample imports, duplicate safety, database constraints and data-quality report.

## Stage 3 — Research automation and prompt orchestration

- Dynamic configurable research request builder.
- Manual prompt generation and AI JSON intake.
- Automated free-provider adapters only after access/license/reliability review.
- Hybrid collection and missing-data prompts.
- Field-level correction requests and controlled merge.

**Exit:** manual and hybrid workflow tests; no unverified data silently becomes canonical.

## Stage 4 — Basketball feature and statistical engines

- Team performance and rolling form.
- Elo/ratings and opponent adjustments.
- Offensive/defensive efficiency and pace.
- Player impact, availability and lineup scenarios.
- Rest, schedule/fatigue and matchup context.
- Scoring distributions and baseline market probabilities.

**Exit:** unit/property tests, historical cutoff correctness and reproducible feature snapshots.

## Stage 5 — ML, neural networks and forecast ensemble

- Scikit-learn baselines and XGBoost.
- PyTorch neural models sized for the local machine.
- Model experiment tracking, calibration and ensemble.
- Monte Carlo simulations (initial configurable default target: 10,000 iterations, with resource controls).
- Forecast and confidence/uncertainty outputs.

**Exit:** chronological validation report; no model is promoted merely because it is newer.

## Stage 6 — Market intelligence and betting decisions

- Bookmaker registry and timestamped odds snapshots.
- Implied probabilities, overround/de-vig, fair odds and expected value.
- Spread/total/team total settlement and push-aware calculations.
- Price movement and market comparison.
- Accumulator probability/correlation and risk evaluation.

**Exit:** settlement/math tests, edge cases, NO BET tests and odds provenance.

## Stage 7 — Paper betting and operator portfolio

- Played/not-placed/pending user decision state.
- Paper tickets, selections, stake/risk policy and journal.
- Portfolio and fixture tracking.
- Explicit separation of forecast, operator action, ticket and settlement.

**Exit:** paper workflow and reconciliation tests.

## Stage 8 — Match lifecycle and post-match review

- Schedule/status monitoring and result prompt generation.
- Completed/live/upcoming research requirements.
- Final result, team/player stats, discrepancy review and correction.
- Reconcile selections and tickets.
- Create labelled outcome/evaluation records.

**Exit:** interrupted/retried review workflow and verified result reconciliation.

## Stage 9 — Continuous learning and governance

- Data/model drift monitoring.
- Error attribution and calibration reports.
- Training eligibility and candidate experiments.
- Champion/challenger evaluation, approval and rollback.
- Model specialization only when supported by sufficient data.

**Exit:** reproducible training pipeline and promotion gates.

## Stage 10 — Reliability, performance and release hardening

- Operational resilience and safe repair completion.
- Backup/restore drills, resource limits, audit/export.
- Security review, complete regression, user experience review.
- Future commercial readiness review without activating paid services.

**Exit:** owner acceptance and release readiness report.

BLVCTrader, BLVCScope football, Soul 04 and Soul 05 are not part of the active feature sequence. Their extension contracts and reserved locations are established separately.
