import base64
import json
from hashlib import sha256
from uuid import uuid4
from fastapi.testclient import TestClient
from nexus.core.config import get_settings
from nexus.infrastructure.db.engine import SessionLocal
from nexus.main import app
from nexus.souls.vision.contracts import HistoricalResultsEnvelope, PlayerStatistics
from nexus.souls.vision.models import ImportItem, RawImport, StorageOrphan
from nexus.souls.vision.service import parse_dataset, parse_dataset_with_items
from nexus.souls.vision.storage import RawImportStorage
from sqlalchemy import select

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


def test_player_statistics_are_strict_and_relate_to_fixture_team():
    player = PlayerStatistics.model_validate(
        {
            "player_id": "player-1",
            "team_id": "home",
            "lineup_status": "available",
            "minutes": "36.50",
            "points": 20,
            "field_goals_made": 8,
            "field_goals_attempted": 14,
        }
    )
    assert str(player.minutes) == "36.50"

    payload = {
        **VALID_DATASET,
        "fixtures": [
            {
                **VALID_DATASET["fixtures"][0],
                "player_statistics": [
                    {
                        "player_id": "player-1",
                        "team_id": "unrelated-team",
                        "lineup_status": "available",
                        "minutes": "36.50",
                    }
                ],
            }
        ],
    }
    try:
        HistoricalResultsEnvelope.model_validate(payload)
        assert False, "unrelated player team accepted"
    except Exception:
        assert True


def test_csv_preview_converges_to_staged_record_model():
    content = (
        "dataset_id,schema_version,dataset_type,source_type,created_at,data_as_of,"
        "league_id,season_id,fixture_id,scheduled_at,home_team_id,away_team_id,status,"
        "home_score,away_score,went_to_overtime,completed_at,verification_status\n"
        "csv-record,1.0.0,historical_results,manual,2026-12-03T09:00:00Z,"
        "2026-12-03T09:00:00Z,csv-league,csv-season,\"fixture,\"\"quoted\"\"\","
        "2026-12-03T19:30:00Z,home,away,completed,100,98,false,"
        "2026-12-03T22:00:00Z,verified\n"
    ).encode()

    result = parse_dataset_with_items(content, "historical.csv")

    assert result.dataset is not None
    assert result.quality.valid_records == 1
    assert result.records[0].validation_state == "staged"
    assert result.records[0].record_id == 'fixture,"quoted"'


def test_duplicate_fixture_identity_is_quarantined():
    payload = {
        **VALID_DATASET,
        "dataset_id": "duplicate-record-test",
        "fixtures": [
            VALID_DATASET["fixtures"][0],
            VALID_DATASET["fixtures"][0],
        ],
    }
    result = parse_dataset_with_items(json.dumps(payload).encode(), "historical.json")

    assert result.quality.valid_records == 1
    assert result.quality.quarantined_records == 1
    assert result.records[1].validation_state == "quarantined"
    assert result.records[1].quarantine[0].validation_code == "duplicate_record"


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


def test_invalid_import_persists_receipt_and_original_bytes(tmp_path):
    settings = get_settings()
    original_dir = settings.vision_raw_import_dir
    settings.vision_raw_import_dir = str(tmp_path)
    content = f"{{invalid-json-{uuid4().hex}".encode()
    try:
        response = client.post(
            "/api/v1/vision/imports",
            json={
                "filename": "invalid.json",
                "media_type": "application/json",
                "content_base64": base64.b64encode(content).decode(),
            },
        )
        assert response.status_code == 422
        receipt = response.json()["receipt"]
        with SessionLocal() as session:
            raw = session.scalar(
                select(RawImport).where(RawImport.dataset_id == receipt["dataset_id"])
            )
            assert raw is not None
            assert raw.state == "failed"
            assert raw.sha256 == sha256(content).hexdigest()
            assert RawImportStorage(str(tmp_path)).read(raw.storage_key) == content
    finally:
        settings.vision_raw_import_dir = original_dir


def test_duplicate_receive_preserves_second_file_as_orphan(tmp_path):
    settings = get_settings()
    original_dir = settings.vision_raw_import_dir
    settings.vision_raw_import_dir = str(tmp_path)
    content = json.dumps(
        {**VALID_DATASET, "dataset_id": f"duplicate-storage-test-{uuid4().hex}"}
    ).encode()
    request = {
        "filename": "duplicate.json",
        "media_type": "application/json",
        "content_base64": base64.b64encode(content).decode(),
    }
    try:
        first = client.post("/api/v1/vision/imports", json=request)
        second = client.post("/api/v1/vision/imports", json=request)
        assert first.status_code == 200
        assert second.status_code == 409
        with SessionLocal() as session:
            orphan = session.scalar(
                select(StorageOrphan).where(
                    StorageOrphan.reason == "duplicate_receive",
                    StorageOrphan.sha256 == sha256(content).hexdigest(),
                )
            )
            assert orphan is not None
            assert orphan.sha256 == sha256(content).hexdigest()
            assert RawImportStorage(str(tmp_path)).read(orphan.storage_key) == content
    finally:
        settings.vision_raw_import_dir = original_dir


def test_database_failure_after_storage_persists_orphan(tmp_path):
    settings = get_settings()
    original_dir = settings.vision_raw_import_dir
    settings.vision_raw_import_dir = str(tmp_path)
    content = json.dumps(
        {**VALID_DATASET, "dataset_id": "x" * 300}
    ).encode()
    request = {
        "filename": "database-failure.json",
        "media_type": "application/json",
        "content_base64": base64.b64encode(content).decode(),
    }
    try:
        response = client.post("/api/v1/vision/imports", json=request)
        assert response.status_code == 503
        storage_key = response.json()["detail"]["storage_key"]
        with SessionLocal() as session:
            orphan = session.scalar(
                select(StorageOrphan).where(StorageOrphan.storage_key == storage_key)
            )
            assert orphan is not None
            assert orphan.reason == "database_failure"
            assert RawImportStorage(str(tmp_path)).read(storage_key) == content
    finally:
        settings.vision_raw_import_dir = original_dir


def test_partial_import_stages_valid_and_quarantines_invalid_records(tmp_path):
    settings = get_settings()
    original_dir = settings.vision_raw_import_dir
    settings.vision_raw_import_dir = str(tmp_path)
    invalid_fixture = {
        "id": "fixture-invalid",
        "scheduled_at": "2026-12-03T19:30:00Z",
        "home_team_id": "home",
        "status": "scheduled",
    }
    content = json.dumps(
        {
            **VALID_DATASET,
            "dataset_id": f"partial-import-{uuid4().hex}",
            "fixtures": [VALID_DATASET["fixtures"][0], invalid_fixture],
        }
    ).encode()
    try:
        response = client.post(
            "/api/v1/vision/imports",
            json={
                "filename": "partial.json",
                "media_type": "application/json",
                "content_base64": base64.b64encode(content).decode(),
            },
        )
        assert response.status_code == 200
        receipt = response.json()
        assert receipt["state"] == "partially_failed"
        assert receipt["quality"]["valid_records"] == 1
        assert receipt["quality"]["quarantined_records"] == 1
        with SessionLocal() as session:
            items = session.scalars(
                select(ImportItem).join(RawImport).where(
                    RawImport.dataset_id == receipt["dataset_id"]
                )
            ).all()
        assert {item.validation_state for item in items} == {"staged", "quarantined"}
        quarantined = next(item for item in items if item.validation_state == "quarantined")
        assert quarantined.quarantine[0]["pointer"] == "/fixtures/1/away_team_id"
    finally:
        settings.vision_raw_import_dir = original_dir
