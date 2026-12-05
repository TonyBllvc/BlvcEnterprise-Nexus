# Data contracts and ingestion pipeline

## Common envelope

Every imported dataset should include: `schema_version`, `dataset_id`, `dataset_type`, `source_type`, `created_at`, `data_as_of`, `sources`, records and `data_quality`. Use UUIDs internally, preserve provider IDs, ISO-8601 timezone-aware timestamps and explicit nulls for missing values.

## Dataset types

- `fixture_research`: upcoming/live fixture research and context.
- `historical_results`: completed games, scores and statistics.
- `odds_snapshot`: bookmaker/market observations at a stated time.
- `post_match_update`: result/statistic corrections or completion updates.
- `field_correction`: targeted correction for a quarantined field/path.

## Pipeline

Raw immutable receipt → parse → schema validation → Pydantic strict validation → business-rule validation → identity resolution → duplicate/conflict checks → staging/quarantine → preview → operator or policy-approved apply → canonical records → derived features.

## Validation

Check supported schema version, required IDs, team distinction, league/season references, date/time validity, score/stat ranges, odds greater than 1 for standard decimal odds where applicable, probabilities in [0,1], valid player/team/fixture relations, completed fixture result requirements and provenance. Market-specific settlement rules must be explicit. Do not infer missing numbers.

## Quality report

Include completeness, field-level errors, warnings, unverified facts, conflicts, stale data, source reliability, prediction eligibility and betting-recommendation eligibility. Missing odds may still permit a basketball forecast but must block price-dependent expected-value advice.

## Partial acceptance

Valid independent records may be staged while invalid records are quarantined. Do not partially apply a logically indivisible record. Preserve raw input and exact field paths for correction prompts. All corrections require record identity, dataset identity and schema-version match.

## Historical data

Historical results are not sufficient for realistic historical betting backtests. Preserve pre-game odds snapshots and, where possible, time-stamped pre-game injury/availability and contextual information. Backtests without this context must be labelled limited.
