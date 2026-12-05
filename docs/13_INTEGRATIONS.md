# Integration strategy

## 1. Common adapter contract

All external sources enter through adapters that normalize into versioned internal contracts. Keep provider-specific response parsing outside domain logic. Every record should carry provider/source identity, external IDs, publication time, retrieval time, source URL/reference where legally available, verification status and content/hash provenance.

## 2. Data providers

Start with manual AI-generated JSON and historical CSV/JSON imports. Later evaluate free or self-hostable providers for fixtures, box scores, player data, injuries and news. Before integrating a source, record API terms, rate limits, attribution requirements, update cadence, coverage, reliability and commercial-use restrictions. Never assume a free endpoint permits commercial redistribution or automated high-volume use.

## 3. Bookmakers

Initial bookmaker focus: BetKing, with manual odds entry/import unless a legitimate supported provider is verified. Store immutable time-stamped prices, market definitions and settlement rules. Do not invent prices or claim live availability without data.

## 4. Generative AI

Initial local candidate: Ollama in a separate CPU-only Docker service. Provider abstraction should permit later llama.cpp or approved remote provider. The prediction pipeline must never wait for or require the LLM.

## 5. Import modes

- Manual: operator-generated prompt, returned JSON/CSV and import.
- Automated: approved adapters collect data.
- Hybrid: automatic collection plus targeted prompt for missing/uncertain fields.

All modes share the same validation, quarantine, reconciliation and canonical persistence pipeline.

## 6. Integration failure

Use timeouts, retry with bounded exponential backoff, circuit breaker and provider isolation. A missing non-critical source produces a freshness/completeness warning. If missing information is essential to a market decision, the system may still show a forecast but must block the affected betting recommendation.

## 7. Future providers

Do not couple the platform to one AI vendor, bookmaker or data provider. Keep adapter contracts and source registry stable so providers can be replaced without rebuilding CourtVision.
