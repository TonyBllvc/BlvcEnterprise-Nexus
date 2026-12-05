# CourtVision — basketball intelligence engine

## Mission

CourtVision is BLVCVision's independent basketball prediction and learning engine. It must assess basketball outcomes and betting markets using traceable evidence and calibrated probabilities. It is not a generative language model and must not depend on one.

## Intelligence layers

1. Data quality and provenance assessment.
2. Basketball domain features: team, player, lineup, matchup, schedule, coaching and availability.
3. Statistical/rating models: Elo, adjusted team strength, regression and scoring distributions.
4. Machine-learning models: XGBoost and benchmark alternatives such as CatBoost/LightGBM when justified.
5. Neural models: PyTorch architectures for structured/temporal patterns when data volume and validation justify them.
6. Scenario and Monte Carlo simulation.
7. Model calibration and ensemble.
8. Market intelligence and expected value.
9. Risk and NO BET decision policy.
10. Post-match evaluation and controlled learning.

## Input/output separation

Every run consumes a versioned, time-bounded feature snapshot and model registry references. It outputs a forecast (projected score, probabilities, distribution/uncertainty, supported market probabilities, explanation references) and a separate betting decision (selection, odds snapshot, fair price, expected value, risk, verdict). A forecast remains available even when the betting verdict is NO BET.

## Engine interfaces

Keep functions/services independent of HTTP and Celery. The same use case can be called from API, worker, test, backtest or future interfaces. Each engine declares required inputs, optional inputs, output contract, version and data-quality requirements.

## Model disagreement

Do not use majority voting as the final rule. Evaluate each model's market-specific historical reliability, calibration, uncertainty, data availability and validation performance. Ensemble weights must be selected using chronological validation, not arbitrary preference.

## Scope

Basketball only in v2.2. NBA is the initial competition focus; the model/data design should allow additional basketball leagues after validation. Do not implement football models here.
