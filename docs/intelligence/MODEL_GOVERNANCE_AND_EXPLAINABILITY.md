# Model governance, explainability and promotion

## Governance

Track every model's ID/version, artifact checksum, training dataset, feature schema/code version, training cutoff, hyperparameters, metrics, calibration, intended market and approval status. MLflow is the initial local experiment/registry candidate.

## Champion/challenger

A production champion remains active while a challenger is evaluated. Promotion requires a predefined evaluation window, chronological/walk-forward testing, calibration checks, sufficient sample size, acceptable risk metrics and owner-defined thresholds. Preserve prior versions and rollback path. No model is promoted merely for newer version or higher accuracy on one metric.

## Drift

Monitor data drift, concept/performance drift, calibration drift, source freshness and model disagreement. Alerts trigger investigation; they do not automatically change model weights without validation.

## Explainability

Use feature attribution appropriate to each model. SHAP is suitable for supported tree-based models such as XGBoost/CatBoost/LightGBM. Evaluate Integrated Gradients/Captum or other appropriate methods for neural models. Explain model contribution, not causal truth. Preserve underlying structured explanation values; optional LLM only narrates them.

## Performance report

Report Brier score, log loss, reliability/calibration, accuracy, market-specific results, ROI/yield with sample size, drawdown and limitations. Separate forecast quality from betting-decision quality.
