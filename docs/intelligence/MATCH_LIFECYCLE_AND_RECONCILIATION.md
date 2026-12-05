# Match lifecycle, operator decisions and post-match reconciliation

## Fixture lifecycle

Discovered → research pending → research ready → predicted → operator decision recorded → scheduled/in progress → completed awaiting verification → result reconciled → post-match evaluated → learning eligible.

External status must distinguish scheduled, delayed, postponed, in progress, suspended, completed and cancelled. Do not infer completion merely because scheduled time passed.

## Operator decision

Per match/selection record `placed`, `not_placed` or `pending_decision`, timestamp, reason and optional note. Keep separate from model verdict. A model may say BET while the operator passes, or NO BET while the operator independently chooses to act; preserve both.

## Result and live state

Pre-match, in-play and final-result snapshots are separate and timestamped. In-play forecasts require a game-state snapshot with period, clock, score and available state. Do not use in-play information in pre-match evaluation.

## Dynamic outcome prompt

Inspect fixture statuses and missing fields. Request final results/box scores for completed games, current state for live games, and still-relevant pre-game information for upcoming games. Avoid requesting already verified fields.

## Field correction

Quarantine invalid fields/records with `dataset_id`, `record_id`, JSON Pointer field path, submitted value, expected type/rule and validation code. Generate a correction prompt for only the affected field(s). The returned correction must match all identifiers and pass validation. Preserve original submission and audit trail.

## Settlement separation

1. Basketball fixture result.
2. Individual betting selection result (win/loss/push/void etc. under market rules).
3. Ticket/accumulator result and financial settlement.

These are separate domain records. Reconciliation must be idempotent, transactional and concurrency-safe.
