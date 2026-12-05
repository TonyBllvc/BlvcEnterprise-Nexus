# JSON contract examples — illustrative v1 envelope

These examples define the intended contract direction. IDs and statistics are fictional examples, not real fixtures or research. The final Pydantic contracts and JSON Schema must be implemented and tested during the data-contract stage. Keep `additionalProperties` policy explicit and version contracts.

## 1. Common research envelope

```json
{
  "schema_version": "1.0.0",
  "dataset_id": "4c9d84a0-4cc5-4d4b-a1d6-0a1fbcb00401",
  "dataset_type": "fixture_research",
  "source_type": "ai_generated",
  "created_at": "2026-12-03T09:00:00Z",
  "data_as_of": "2026-12-03T08:55:00Z",
  "league": {"id": "nba", "name": "National Basketball Association"},
  "season": {"id": "nba-2026-2027", "name": "2026-2027"},
  "sources": [],
  "teams": [],
  "fixtures": [],
  "data_quality": {
    "status": "partially_verified",
    "warnings": [],
    "errors": [],
    "can_run_prediction": true,
    "can_recommend_bet": false
  }
}
```

## 2. Source record

```json
{
  "id": "source-001",
  "source_type": "official_team_report",
  "name": "Official team injury report",
  "url": null,
  "publisher": "Example publisher",
  "published_at": "2026-12-03T07:30:00Z",
  "retrieved_at": "2026-12-03T08:00:00Z",
  "verification_status": "verified",
  "reliability_level": "high"
}
```

Supported source categories should include official league/team, statistical provider, bookmaker, journalism, expert analysis, community discussion, AI-generated and manual entry. AI-generated output is not itself verification; preserve underlying sources where possible.

## 3. Team statistics record

```json
{
  "team_id": "team-example-home",
  "season_id": "nba-2026-2027",
  "scope": "last_10",
  "cutoff_at": "2026-12-03T08:55:00Z",
  "games_played": 10,
  "wins": 7,
  "losses": 3,
  "points_scored_average": 116.4,
  "points_conceded_average": 109.8,
  "scoring_margin_average": 6.6,
  "offensive_rating": 118.2,
  "defensive_rating": 110.5,
  "net_rating": 7.7,
  "pace": 99.1,
  "effective_field_goal_percentage": 0.558,
  "true_shooting_percentage": 0.602,
  "turnover_percentage": 0.128,
  "offensive_rebound_percentage": 0.276,
  "defensive_rebound_percentage": 0.731,
  "free_throw_rate": 0.241,
  "field_goal_percentage": 0.481,
  "three_point_percentage": 0.372,
  "free_throw_percentage": 0.794,
  "source_ids": ["source-001"]
}
```

Scopes may include season-to-date, last 5/10/15/20, home, away and custom date range. Every aggregate has a cutoff and source lineage. Do not include games after the prediction cutoff.

## 4. Fixture record

```json
{
  "id": "fixture-example-001",
  "league_id": "nba",
  "season_id": "nba-2026-2027",
  "home_team_id": "team-example-home",
  "away_team_id": "team-example-away",
  "scheduled_at": "2026-12-04T00:30:00Z",
  "timezone": "America/New_York",
  "status": "scheduled",
  "actual_result": null,
  "team_statistics": {},
  "availability": [],
  "roster_changes": [],
  "coaching_changes": [],
  "head_to_head": {},
  "market_odds": [],
  "news_and_sentiment": []
}
```

A scheduled fixture must not contain an actual result. A completed fixture requires a result record with verification status and sources.

## 5. Player availability

```json
{
  "player_id": "player-example-001",
  "team_id": "team-example-home",
  "fixture_id": "fixture-example-001",
  "status": "questionable",
  "injury_type": "ankle",
  "injury_description": "Example report description",
  "expected_return": null,
  "minutes_restriction": null,
  "source_id": "source-001",
  "reported_at": "2026-12-03T07:30:00Z",
  "verified_at": null,
  "verification_status": "reported",
  "confidence": "medium"
}
```

Statuses: available, probable, questionable, doubtful, out and unknown. A questionable player must not silently be treated as available. Evaluate scenario variants when material.

## 6. Odds snapshot

```json
{
  "id": "odds-example-001",
  "fixture_id": "fixture-example-001",
  "bookmaker_id": "betking",
  "market_type": "moneyline",
  "period": "full_game",
  "selection": "home",
  "decimal_odds": "1.85",
  "handicap": null,
  "total_line": null,
  "is_available": true,
  "source_id": "source-odds-001",
  "captured_at": "2026-12-03T08:30:00Z"
}
```

Use decimal strings/Decimal in API and NUMERIC in PostgreSQL for exactness. Preserve every snapshot; do not overwrite price history. Store bookmaker settlement and overtime rules separately.

## 7. Historical results

```json
{
  "schema_version": "1.0.0",
  "dataset_id": "historical-example-001",
  "dataset_type": "historical_results",
  "source_type": "manual",
  "created_at": "2026-12-03T09:00:00Z",
  "data_as_of": "2026-12-03T09:00:00Z",
  "league_id": "nba",
  "season_id": "nba-2026-2027",
  "sources": [],
  "fixtures": [
    {
      "id": "historical-fixture-001",
      "scheduled_at": "2026-11-20T19:30:00Z",
      "home_team_id": "team-example-home",
      "away_team_id": "team-example-away",
      "status": "completed",
      "actual_result": {
        "home_score": 115,
        "away_score": 108,
        "period_scores": {"home": [28, 29, 30, 28], "away": [26, 27, 29, 26]},
        "went_to_overtime": false,
        "completed_at": "2026-11-21T02:00:00Z",
        "verification_status": "verified"
      },
      "team_statistics": {
        "home": {
          "field_goals_made": 42,
          "field_goals_attempted": 88,
          "three_pointers_made": 14,
          "three_pointers_attempted": 36,
          "free_throws_made": 17,
          "free_throws_attempted": 21,
          "rebounds": 45,
          "offensive_rebounds": 11,
          "assists": 25,
          "steals": 8,
          "blocks": 5,
          "turnovers": 12
        },
        "away": {
          "field_goals_made": 40,
          "field_goals_attempted": 89,
          "three_pointers_made": 12,
          "three_pointers_attempted": 35,
          "free_throws_made": 16,
          "free_throws_attempted": 20,
          "rebounds": 41,
          "offensive_rebounds": 9,
          "assists": 22,
          "steals": 6,
          "blocks": 4,
          "turnovers": 15
        }
      },
      "odds_snapshots": [],
      "source_ids": []
    }
  ]
}
```

All scores/stats above are fictional schema examples. Historical results alone do not establish historical betting profitability; time-stamped pregame odds and pregame information are required for a credible betting backtest.

## 8. Prediction result

```json
{
  "prediction_id": "prediction-example-001",
  "fixture_id": "fixture-example-001",
  "generated_at": "2026-12-03T09:30:00Z",
  "model_version": "courtvision-candidate-0.1.0",
  "input_snapshot_id": "snapshot-example-001",
  "projected_scores": {"home": 115.5, "away": 109.2, "total": 224.7, "margin": 6.3},
  "win_probabilities": {"home": 0.68, "away": 0.32},
  "markets": {
    "moneyline": {"home_probability": 0.68, "away_probability": 0.32},
    "spread": {"line": -4.5, "home_cover_probability": 0.56, "away_cover_probability": 0.44},
    "total_points": {"line": 225.5, "over_probability": 0.48, "under_probability": 0.52}
  },
  "model_agreement": {"models_evaluated": 5, "home_win_votes": 4, "away_win_votes": 1},
  "data_quality": {"score": 92, "status": "good"},
  "risk_assessment": {"classification": "moderate", "warnings": []}
}
```

Probabilities and scores here are illustrative, not real forecasts. Final schema must include uncertainty/distribution, cutoff, feature/model versions, market rules and explanation references.

## 9. Data quality

```json
{
  "status": "partially_verified",
  "completeness_percentage": 92.5,
  "verified_fields": 45,
  "unverified_fields": 3,
  "missing_fields": 2,
  "warnings": ["One player availability report is unverified"],
  "errors": [],
  "can_run_prediction": true,
  "can_recommend_bet": false
}
```

Prediction eligibility and betting-decision eligibility are separate. A dataset can support a forecast but not a price-based recommendation.

## 10. Accumulator decision (conceptual)

Store slip ID, creation time, target/actual combined odds, selection references, individual odds/probabilities, joint probability, expected value, correlation assessment, risk, decision and settlement state. Never derive joint probability by multiplying marginal probabilities unless independence is justified. Same-game markets are commonly dependent.
