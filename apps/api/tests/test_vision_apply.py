import base64
import json
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import select, text

from nexus.core.config import get_settings
from nexus.infrastructure.db.engine import SessionLocal
from nexus.main import app
from nexus.souls.vision.apply import apply_dataset
from nexus.souls.vision.models import (
    ApplyAudit,
    ApplyOperation,
    Fixture,
    FixtureParticipant,
    FixtureResult,
    ImportItem,
    PlayerGameStat,
    RawImport,
    TeamGameStat,
)


client = TestClient(app)


def dataset_payload(*, suffix=None, period_totals=True):
    suffix = suffix or uuid4().hex
    source_id = f"source-{suffix}"
    return {
        "schema_version": "1.0.0",
        "dataset_id": f"apply-{suffix}",
        "dataset_type": "historical_results",
        "source_type": "manual",
        "created_at": "2026-12-03T09:00:00Z",
        "data_as_of": "2026-12-03T09:00:00Z",
        "league_id": f"league-{suffix}",
        "season_id": f"season-{suffix}",
        "sources": [
            {
                "id": source_id,
                "source_type": "manual",
                "name": "Test Source",
                "verification_status": "verified",
            }
        ],
        "fixtures": [
            {
                "id": f"fixture-{suffix}",
                "scheduled_at": "2026-12-03T19:30:00Z",
                "home_team_id": f"home-{suffix}",
                "away_team_id": f"away-{suffix}",
                "status": "completed",
                "actual_result": {
                    "home_score": 100,
                    "away_score": 98,
                    "period_scores": {
                        "home": [25, 25, 25, 25] if period_totals else [25, 25, 25, 24],
                        "away": [24, 24, 25, 25],
                    },
                    "went_to_overtime": False,
                    "completed_at": "2026-12-03T22:00:00Z",
                    "verification_status": "verified",
                },
                "team_statistics": {
                    "home": {
                        "field_goals_made": 35,
                        "field_goals_attempted": 70,
                        "three_pointers_made": 10,
                        "three_pointers_attempted": 30,
                        "free_throws_made": 10,
                        "free_throws_attempted": 12,
                        "offensive_rebounds": 10,
                        "defensive_rebounds": 20,
                        "total_rebounds": 30,
                        "assists": 20,
                        "steals": 5,
                        "blocks": 3,
                        "turnovers": 12,
                        "fouls": 18,
                    },
                    "away": {
                        "field_goals_made": 34,
                        "field_goals_attempted": 68,
                        "three_pointers_made": 9,
                        "three_pointers_attempted": 28,
                        "free_throws_made": 12,
                        "free_throws_attempted": 14,
                        "offensive_rebounds": 9,
                        "defensive_rebounds": 19,
                        "total_rebounds": 28,
                        "assists": 18,
                        "steals": 4,
                        "blocks": 2,
                        "turnovers": 11,
                        "fouls": 17,
                    },
                },
                "player_statistics": [
                    {
                        "player_id": f"player-{suffix}",
                        "team_id": f"home-{suffix}",
                        "lineup_status": "available",
                        "minutes": "36.50",
                        "points": 20,
                        "field_goals_made": 8,
                        "field_goals_attempted": 14,
                        "three_pointers_made": 2,
                        "three_pointers_attempted": 5,
                        "free_throws_made": 2,
                        "free_throws_attempted": 2,
                    }
                ],
                "source_ids": [source_id],
            }
        ],
    }


def submit_dataset(tmp_path, payload):
    settings = get_settings()
    original_dir = settings.vision_raw_import_dir
    settings.vision_raw_import_dir = str(tmp_path)
    content = json.dumps(payload).encode()
    try:
        response = client.post(
            "/api/v1/vision/imports",
            json={
                "filename": "apply.json",
                "media_type": "application/json",
                "content_base64": base64.b64encode(content).decode(),
            },
        )
        assert response.status_code == 200
        return response.json()
    finally:
        settings.vision_raw_import_dir = original_dir


def apply_via_api(tmp_path, dataset_id, operation_key):
    settings = get_settings()
    original_dir = settings.vision_raw_import_dir
    settings.vision_raw_import_dir = str(tmp_path)
    settings.vision_operator_secret = "test-only-secret"
    try:
        return client.post(
            "/api/v1/vision/apply",
            headers={"X-Nexus-Operator-Secret": "test-only-secret"},
            json={
                "dataset_id": dataset_id,
                "confirmation": "APPLY_CANONICAL",
                "idempotency_key": operation_key,
            },
        )
    finally:
        settings.vision_raw_import_dir = original_dir
        settings.vision_operator_secret = None


def test_atomic_apply_and_exact_replay(tmp_path):
    payload = dataset_payload()
    receipt = submit_dataset(tmp_path, payload)
    operation_key = f"operation-{uuid4().hex}"

    first = apply_via_api(tmp_path, payload["dataset_id"], operation_key)
    replay = apply_via_api(tmp_path, payload["dataset_id"], operation_key)

    assert first.status_code == 200
    assert replay.status_code == 200
    assert replay.json() == first.json()
    with SessionLocal() as session:
        fixture = session.scalar(
            select(Fixture).where(Fixture.external_id == payload["fixtures"][0]["id"])
        )
        assert fixture is not None
        assert len(session.scalars(
            select(FixtureParticipant).where(FixtureParticipant.fixture_id == fixture.id)
        ).all()) == 2
        assert session.get(FixtureResult, fixture.id) is not None
        assert len(session.scalars(
            select(TeamGameStat).where(TeamGameStat.fixture_id == fixture.id)
        ).all()) == 2
        assert len(session.scalars(
            select(PlayerGameStat).where(PlayerGameStat.fixture_id == fixture.id)
        ).all()) == 1
        operation = session.scalar(
            select(ApplyOperation).where(ApplyOperation.operation_key == operation_key)
        )
        assert operation is not None
        assert operation.state == "succeeded"
        assert operation.attempt_count == 1
        assert session.scalar(
            select(ApplyAudit).where(ApplyAudit.idempotency_key == operation_key)
        ) is not None
        assert session.scalar(
            select(RawImport).where(RawImport.dataset_id == payload["dataset_id"])
        ).state == "applied"
        assert session.scalars(
            select(ImportItem).join(RawImport).where(
                RawImport.dataset_id == payload["dataset_id"]
            )
        ).all()[0].validation_state == "applied"
    assert receipt["state"] == "staged"


def test_concurrent_apply_serializes_and_replays(tmp_path):
    payload = dataset_payload()
    submit_dataset(tmp_path, payload)
    operation_key = f"operation-{uuid4().hex}"
    settings = get_settings()
    original_dir = settings.vision_raw_import_dir
    settings.vision_raw_import_dir = str(tmp_path)
    try:
        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(
                executor.map(
                    lambda _: apply_dataset(
                        dataset_id=payload["dataset_id"],
                        operation_key=operation_key,
                        actor="concurrency-test",
                        raw_import_dir=str(tmp_path),
                    ),
                    range(2),
                )
            )
    finally:
        settings.vision_raw_import_dir = original_dir

    assert results[0] == results[1]
    with SessionLocal() as session:
        assert len(session.scalars(
            select(Fixture).where(
                Fixture.external_id == payload["fixtures"][0]["id"]
            )
        ).all()) == 1
        assert len(session.scalars(
            select(ApplyOperation).where(
                ApplyOperation.operation_key == operation_key
            )
        ).all()) == 1


def test_apply_rollback_persists_separate_failure_state(tmp_path):
    payload = dataset_payload(period_totals=False)
    submit_dataset(tmp_path, payload)
    operation_key = f"operation-{uuid4().hex}"

    response = apply_via_api(tmp_path, payload["dataset_id"], operation_key)

    assert response.status_code == 503
    with SessionLocal() as session:
        assert session.scalar(
            select(Fixture).where(
                Fixture.external_id == payload["fixtures"][0]["id"]
            )
        ) is None
        operation = session.scalar(
            select(ApplyOperation).where(ApplyOperation.operation_key == operation_key)
        )
        assert operation is not None
        assert operation.state == "failed"
        assert operation.error_code
        assert operation.recovery["operation_key"] == operation_key
        assert session.scalar(
            select(RawImport).where(RawImport.dataset_id == payload["dataset_id"])
        ).state == "staged"
        assert session.scalar(
            select(ApplyAudit).where(ApplyAudit.idempotency_key == operation_key)
        ) is None


def test_failure_state_persistence_failure_requires_recovery(tmp_path):
    payload = dataset_payload(period_totals=False)
    submit_dataset(tmp_path, payload)
    operation_key = f"operation-{uuid4().hex}"
    with SessionLocal.begin() as session:
        session.execute(
            text(
                """
                CREATE FUNCTION fail_apply_operation_failure()
                RETURNS trigger AS $$
                BEGIN
                    IF NEW.state = 'failed' THEN
                        RAISE EXCEPTION 'injected failure-state persistence failure';
                    END IF;
                    RETURN NEW;
                END;
                $$ LANGUAGE plpgsql
                """
            )
        )
        session.execute(
            text(
                """
                CREATE TRIGGER fail_apply_operation_failure
                BEFORE INSERT OR UPDATE ON vision_apply_operation
                FOR EACH ROW EXECUTE FUNCTION fail_apply_operation_failure()
                """
            )
        )
    try:
        response = apply_via_api(tmp_path, payload["dataset_id"], operation_key)
        assert response.status_code == 503
        assert "failure state" in response.json()["detail"]["message"]
    finally:
        with SessionLocal.begin() as session:
            session.execute(text("DROP TRIGGER fail_apply_operation_failure ON vision_apply_operation"))
            session.execute(text("DROP FUNCTION fail_apply_operation_failure()"))


def test_changed_operation_key_for_same_dataset_is_conflict(tmp_path):
    payload = dataset_payload()
    submit_dataset(tmp_path, payload)
    first = apply_via_api(tmp_path, payload["dataset_id"], f"operation-{uuid4().hex}")
    assert first.status_code == 200

    second = apply_via_api(tmp_path, payload["dataset_id"], f"operation-{uuid4().hex}")

    assert second.status_code == 409


def test_retry_after_interrupted_operation_does_not_duplicate(tmp_path):
    payload = dataset_payload()
    submit_dataset(tmp_path, payload)
    operation_key = f"operation-{uuid4().hex}"
    settings = get_settings()
    original_dir = settings.vision_raw_import_dir
    settings.vision_raw_import_dir = str(tmp_path)
    try:
        with SessionLocal.begin() as session:
            raw = session.scalar(
                select(RawImport).where(RawImport.dataset_id == payload["dataset_id"])
            )
            fingerprint = sha256(
                f"{payload['dataset_id']}:{operation_key}:{raw.sha256}:{raw.byte_length}".encode()
            ).hexdigest()
            session.add(
                ApplyOperation(
                    raw_import_id=raw.id,
                    operation_key=operation_key,
                    request_fingerprint=fingerprint,
                    state="interrupted",
                    attempt_count=1,
                )
            )
        result = apply_dataset(
            dataset_id=payload["dataset_id"],
            operation_key=operation_key,
            actor="retry-test",
            raw_import_dir=str(tmp_path),
        )
        assert result["state"] == "applied"
    finally:
        settings.vision_raw_import_dir = original_dir
