# Product Requirements Document — BlvcEnterprise Nexus v2.2

## 1. Product identity

- **Product:** BlvcEnterprise Nexus
- **Descriptor:** Intelligence & Decision Platform
- **Primary active soul:** BLVCVision
- **BLVCVision engine:** CourtVision
- **Version:** 2.2
- **Operating model:** local-first, private developer-operator environment

Nexus is a new codebase and new Docker project. The existing `BlvcEnterprise` directory and containers must remain untouched.

## 2. Product purpose

Build a commercially minded, modular intelligence platform. Its first active product, BLVCVision, researches basketball fixtures, validates and reconciles structured data, models match outcomes and betting markets, records operator decisions, evaluates outcomes and improves models through controlled learning.

The application is not an educational betting course and does not promise profits. It must provide evidence-based forecasts, explain uncertainty and recommend **NO BET** when the available price, data quality or risk conditions do not justify a wager. Even when the decision is NO BET, show the most likely forecast and its probability assessment.

## 3. Product structure: five souls

1. **BLVCTrader** — stock-exchange trading product; reserved, Coming Soon.
2. **BLVCVision** — basketball betting and analytics; active build focus.
3. **BLVCScope** — future football prediction, betting and analytics; reserved, Coming Soon. Football logic must not leak into CourtVision.
4. **Soul 04** — reserved, identity and purpose undecided.
5. **Soul 05** — reserved, identity and purpose undecided.

The shared platform provides shell, identity, configuration, notifications, audit, storage, monitoring and extension contracts. Each soul owns its domain logic and data boundaries.

## 4. Primary BLVCVision capabilities

### 4.1 Research and data
- Configurable league, date/time window, fixture count, team count, historical lookback, seasons, bookmakers, markets and data requirements.
- Manual AI research prompt generation and JSON import.
- CSV/JSON historical import.
- Automated provider adapters when suitable free/local sources are available.
- Hybrid collection: automated sources plus targeted prompts for gaps.
- Source provenance, publication/retrieval timestamps, verification and freshness.
- Duplicate detection, entity resolution, conflict detection and field-level quarantine/correction.

### 4.2 Basketball analysis
- Team performance, recent form, home/away splits and season context.
- Offensive/defensive efficiency, pace and scoring distributions.
- Player performance, expected minutes, availability, lineup/rotation impact.
- Schedule congestion, fatigue, travel and rest where data is available.
- Matchup history and context, coaching and roster changes.
- Scenario analysis for uncertain player availability and material game conditions.
- News and sentiment as lower-weight, source-labelled evidence, never unverified fact.

### 4.3 Prediction and betting intelligence
- Independent statistical, rating, machine-learning and neural-network models.
- Calibrated ensemble with model disagreement and uncertainty reporting.
- Projected scores and probabilities for supported markets.
- Moneyline, spread, totals and team totals initially; market support must be explicit.
- Bookmaker odds snapshots, margin/overround analysis, fair odds, expected value and price movement.
- Accumulator analysis with dependence/correlation checks; do not assume all selections are independent.
- Distinct forecast result and betting decision. NO BET remains a valid decision.

### 4.4 Match lifecycle and learning
- Track researched fixtures from discovery through final result and post-match evaluation.
- Record whether the operator placed, did not place or has not decided on a selection.
- Generate targeted prompts for completed, live, upcoming or incomplete matches.
- Match result, betting selection result and ticket settlement are separate records.
- Preserve immutable prediction inputs and model versions.
- Evaluate outcomes, calibration, data quality and decision quality.
- Train challenger models and promote only after chronological validation.

### 4.5 Operational intelligence
- Health, data freshness, queue and model availability monitoring.
- Isolate a failing non-critical component and continue safe unaffected work.
- Controlled retries, restart/recovery, reconciliation and repair of known safe conditions.
- Safe mode for critical integrity or security incidents.
- Clear developer-operator notifications and recommended actions.
- Durable jobs/checkpoints and recovery after application or machine shutdown.

## 5. Operator experience

- Private local operator access; one owner/operator initially.
- Full visibility and control over configurations and automation.
- Dynamic help, manual, contextual tooltips, hints and searchable FAQ.
- System Advisor that explains recommendations and operational notices.
- Match portfolio and post-match review.
- Appearance settings with platform and soul-specific theme configuration.
- Component behaviour settings for toast, alert, modal, drawer and related controls.
- Notification sounds, individually configurable and disabled by default.

## 6. Future commercialization

Plan for future public hosting, multi-user/organization support, tenant isolation, billing, subscription/entitlements, licensing, customer onboarding, public SEO website and external deployment. These are architecture considerations, not active local-release features. No paid service is required for the initial local system.

## 7. Non-functional requirements

- Database integrity enforced in PostgreSQL, SQLAlchemy and application validation.
- Strong Python and TypeScript typing; strict validation at boundaries.
- Modular monolith with independent domain boundaries and isolated workers.
- Fault isolation, graceful degradation and controlled recovery.
- Security-first treatment of secrets, operator actions and live execution.
- Deterministic, reproducible model evaluation and no future-data leakage.
- Persistent work records, checkpointing and safe restart/resumption.
- Testable, documented and versioned APIs and data contracts.
- Local operation without a paid AI/cloud dependency.

## 8. Initial exclusions

- No copying or modifying the old application's source/database/volumes.
- No automatic real-money bet placement in the first local release.
- No promise or representation of guaranteed betting profits or insider information.
- No automatic source-code self-modification.
- No mandatory cloud LLM or paid AI API.
- No Kubernetes or microservices split without a measured requirement.
- No active BLVCTrader, BLVCScope football, Soul 04 or Soul 05 implementation in the BLVCVision-first build.

## 9. Success measures

Success is measured by verified data quality, traceable predictions, calibrated probabilities, chronological backtest quality, market-specific performance, dependable workflows, recovery correctness, operator comprehension and maintainable extension boundaries—not by raw prediction volume or a few winning bets.
