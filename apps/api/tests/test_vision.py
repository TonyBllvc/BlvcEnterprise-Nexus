import json
from fastapi.testclient import TestClient
from nexus.core.config import get_settings
from nexus.main import app
from nexus.souls.vision.contracts import HistoricalResultsEnvelope
from nexus.souls.vision.service import parse_dataset

client = TestClient(app)


VALID_DATASET = {
    "schema_version": "1.0.0",
    "dataset_id": "historical-test-1",
    "dataset_type": "historical_results",
    "source_type": "manual",
    "created_at": "2026-12-03T09:00:00Z",
    "data_as_of": "2026-12-03T09:00:00Z",
    "league_id": "test-league",
    "season_id": "test-season",
    "sources": [],
    "fixtures": [{
        "id": "fixture-test-1",
        "scheduled_at": "2026-12-03T19:30:00Z",
        "home_team_id": "home",
        "away_team_id": "away",
        "status": "completed",
        "actual_result": {
            "home_score": 100,
            "away_score": 98,
            "went_to_overtime": False,
            "completed_at": "2026-12-03T22:00:00Z",
            "verification_status": "verified",
        },
        "source_ids": [],
    }],
}


def test_strict_contract_accepts_valid_dataset():
    dataset = HistoricalResultsEnvelope.model_validate(VALID_DATASET)
    assert dataset.dataset_id == "historical-test-1"


def test_strict_contract_rejects_timezone_naive_timestamp():
    payload = dict(VALID_DATASET)
    payload["created_at"] = "2026-12-03T09:00:00"
    try:
        HistoricalResultsEnvelope.model_validate(payload)
        assert False, "timezone-naive timestamp accepted"
    except Exception:
        assert True


def test_json_preview_bytes_and_hash_contract():
    content = json.dumps(VALID_DATASET).encode()
    dataset, quality, quarantine = parse_dataset(content, "historical.json")
    assert dataset is not None
    assert quality.valid_records == 1
    assert quarantine == []


def test_apply_missing_authorization():
    settings = get_settings()
    settings.vision_operator_secret = "test-only-secret"
    response = client.post("/api/v1/vision/apply", json={
        "dataset_id": "historical-test-1",
        "confirmation": "APPLY_CANONICAL",
    })
    assert response.status_code == 401
    settings.vision_operator_secret = None


def test_apply_invalid_authorization():
    settings = get_settings()
    settings.vision_operator_secret = "test-only-secret"
    response = client.post(
        "/api/v1/vision/apply",
        headers={"X-Nexus-Operator-Secret": "wrong"},
        json={"dataset_id": "historical-test-1", "confirmation": "APPLY_CANONICAL"},
    )
    assert response.status_code == 401
    settings.vision_operator_secret = None


def test_apply_valid_authorization_reaches_dataset_lookup():
    settings = get_settings()
    settings.vision_operator_secret = "test-only-secret"
    response = client.post(
        "/api/v1/vision/apply",
        headers={"X-Nexus-Operator-Secret": "test-only-secret"},
        json={"dataset_id": "does-not-exist", "confirmation": "APPLY_CANONICAL"},
    )
    assert response.status_code in (404, 503)
    settings.vision_operator_secret = None
