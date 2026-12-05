# Basketball statistical feature catalog

This catalog is a planned feature reference, not an assertion that every metric is already implemented. The feature engineering stage must document formulas, data requirements, cutoff logic, sample-size handling and tests for each metric.

## 1. Core team performance

- Games played, wins/losses, win rate.
- Points scored/conceded per game and scoring margin.
- Home/away splits.
- Season-to-date and rolling windows (5/10/15/20 games, configurable).
- Strength of schedule and opponent-adjusted performance when reliable opponent data exists.
- Variance, consistency and trend/slope measures, not just averages.

## 2. Box-score and efficiency inputs

Field goals made/attempted, 3-pointers made/attempted, free throws made/attempted, offensive/defensive/total rebounds, assists, steals, blocks, turnovers, fouls, minutes and possession estimates.

Common derived metrics (definitions must be versioned):
- eFG% = (FGM + 0.5 × 3PM) / FGA.
- TS% = Points / [2 × (FGA + 0.44 × FTA)] using the chosen league convention.
- Offensive rating = points scored per 100 possessions.
- Defensive rating = points allowed per 100 possessions.
- Net rating = offensive rating − defensive rating.
- Pace = estimated possessions per team per 48 minutes (adjusted for competition/game length where needed).
- Turnover rate, offensive rebound rate, defensive rebound rate and free-throw rate using explicitly defined denominators.

Do not mix provider-specific formulas without recording the definition/source.

## 3. Player impact and availability

Minutes, usage, points/rebounds/assists, shooting efficiency, turnovers, on/off impact where available, role, expected minutes, lineup combinations, position/size matchup, availability status and minutes restriction. Separate observed statistics from projected minutes and uncertain assumptions.

## 4. Schedule and fatigue

Days of rest, back-to-back, games in rolling 7/14-day windows, travel distance/timezone changes when reliable, consecutive road/home games and overtime in recent fixtures. Missing travel data must not be guessed.

## 5. Matchup and context

Offensive style versus opponent defence, pace interaction, rim/three-point profile where available, rebounding mismatch, turnover pressure, foul/free-throw profile, home-court, season phase, coaching/roster change timing and head-to-head context. Head-to-head is a weak contextual feature unless sample relevance is justified; do not over-weight old meetings with changed rosters.

## 6. Data windows and leakage

Every aggregate includes `window_start`, `window_end`, `computed_at`, `available_at`/source cutoff and feature-definition version. A prediction uses only data available by its `prediction_cutoff`. Use chronological splits and point-in-time joins. Never calculate a rolling feature using the target game or any later game.

## 7. Feature governance

Record missingness, imputation method, outlier handling, normalization and feature version. Prefer explicit missing indicators and robust training-time transforms. Do not silently fill unknown injury status as available or unknown odds as a market price.
