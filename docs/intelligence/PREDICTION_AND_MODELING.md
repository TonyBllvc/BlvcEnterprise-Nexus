# Basketball prediction and modeling methodology

## Model families

- Basketball-specific rating/strength models (Elo and adjusted variants).
- Recent-form and rolling performance models with time cutoffs.
- Offensive/defensive efficiency and pace-based scoring models.
- Regression/logistic and distributional statistical baselines.
- Gradient boosting (XGBoost initially; CatBoost/LightGBM benchmark candidates).
- PyTorch neural models for suitable structured/temporal features when data warrants them.
- Scenario analysis and Monte Carlo simulation.

## Feature domains

Team strength, efficiency, pace, shooting/rebounding/turnover/free-throw rates, home/away, rest and schedule congestion, travel where available, player availability/minutes/impact, lineup/rotation, coaching/roster changes, matchup context, season and recent form. News/sentiment is source-labelled and weak/optional; do not treat public commentary as verified fact.

## Feature timing

Every feature records its effective time and availability time. For pre-match prediction, use only information available at the prediction cutoff. Preserve raw source times. Prevent target leakage and future-data leakage in training/backtesting.

## Forecast output

Projected home/away score and total/margin, calibrated win probabilities, probability distributions/uncertainty, supported market probabilities, model-level results, ensemble result, data quality and key explanation references. A likely winner is shown even when no bet is recommended.

## Separate betting decision

Bet/no-bet assessment uses the exact captured bookmaker odds, market rules, price margin, calibrated model probability, uncertainty, expected value and risk policy. Missing/stale odds blocks price-based advice, not the underlying forecast.

## Simulation

Monte Carlo is configurable; 10,000 iterations is an initial target, not an unconditional requirement. Use reproducible seeds for evaluation and resource limits. Simulations must be calibrated to realistic basketball scoring distributions and validate assumptions.
