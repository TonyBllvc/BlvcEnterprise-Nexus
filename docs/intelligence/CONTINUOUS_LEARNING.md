# Continuous learning and feedback

## Learning loop

Capture sources → validate/reconcile → create time-aware features → forecast → preserve immutable input/model/odds snapshot → collect final game data → settle selections/tickets separately → evaluate forecasts and decisions → attribute errors → create eligible training observations → train candidate → chronological validation → controlled promotion/rollback → monitor drift.

## Error attribution

Distinguish data error, stale/missing information, source conflict, feature error, model uncertainty, calibration issue, market-price issue, decision-policy issue, execution issue and normal stochastic outcome. A single losing bet does not prove the model is wrong.

## Training eligibility

Only verified labels and feature sets with correct time boundaries may enter training. Preserve dataset version, feature code version, schema version, cutoff, source and training lineage. Do not use unverified or post-cutoff data in historical features.

## Cadence

Use configurable scheduled/threshold-based evaluations. Do not retrain blindly after every result. Candidate model training runs separately from production inference and must not change the champion model automatically.

## Outcomes

Track forecast metrics (Brier score, log loss, calibration, accuracy), market metrics (CLV when valid price history exists), decision metrics (ROI/yield, drawdown and sample size), and data/operational metrics. Segment by league, market, odds range and context when enough samples exist.
