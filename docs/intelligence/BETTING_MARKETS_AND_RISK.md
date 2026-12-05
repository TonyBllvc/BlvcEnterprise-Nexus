# Betting market intelligence and risk

## Markets

Initial support: moneyline, spread/handicap, full-game total points and team totals; additional periods/markets only after explicit market and settlement contracts are defined. Preserve overtime and bookmaker-specific settlement rules.

## Odds history

Store bookmaker, fixture, market, period, selection, line, decimal odds, availability, captured_at, source and provider reference. Append new observations; do not overwrite past odds. Manual BetKing price entry is acceptable initially. Never fabricate current prices.

## Calculations

Calculate implied probability, overround, de-vigged market estimates, fair odds and expected value with exact Decimal arithmetic and market-specific push/void treatment. State assumptions. Price must be timestamped and sufficiently fresh for a recommendation.

## Decision policy

Forecast probability and bet decision are separate. NO BET if required data is missing/stale, model uncertainty is too high, expected value is insufficient, edge is not robust, market rules are unclear or risk limits fail. Always show the most likely forecast separately.

## Accumulators

Do not multiply marginal probabilities unless independence is justified. Evaluate same-game and cross-game dependence, joint probability, correlation, market pricing, combined odds and risk. One selection per fixture initially unless a validated joint model supports more.

## Responsible operation

Paper-first. No automatic real-money submissions in initial local release. Apply stake caps, exposure limits, daily loss/freeze controls and clear operator approvals to any future live path. Never chase losses or frame predictions as guaranteed profit.
