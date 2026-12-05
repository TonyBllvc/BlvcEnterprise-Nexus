# Dynamic research and automation

## Research request configuration

The operator can select league(s), fixtures/games count, teams count, teams include/exclude, date/time range, timezone, historical lookback per team, season(s), bookmakers, odds requirement, markets, injury/news/player/stat requirements, source preferences and manual/automatic/hybrid mode. Every option has an explicit default and validation rule. Optional values remain optional rather than silently assumed.

## Modes

- Manual: generate prompt and versioned JSON contract for an external AI; operator imports response.
- Automated: approved provider adapters retrieve data.
- Hybrid: automated providers collect available data; system prompts only for important missing/conflicting fields.

## Dynamic prompt generation

Read the requested scope and current canonical/staged data. Generate only the missing or stale information required for the selected workflow. Include fixture/player/provider identifiers, data cutoff, timezone, requested field paths, schema version, sources and published/retrieved timestamps. Never ask an AI to invent missing values. Ask for explicit `null`/unknown when a fact cannot be verified.

## Prompt correction

If an import fails, produce a targeted correction request using dataset ID, record ID and JSON Pointer field path. Ask for the specific field(s) only, plus source/provenance. Validate the response before merging. Conflicts require review.

## Automation controls

Configurable schedules, provider enablement, rate limits, timeouts, retry/backoff, queue priority and maximum job/resource budgets. Manual and automated inputs converge on the same pipeline. The LLM may help compose requests but does not bypass the deterministic contract generator or validators.
