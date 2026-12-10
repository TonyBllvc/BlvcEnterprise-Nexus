from uuid import uuid4

from fastapi.testclient import TestClient

from nexus.core.config import get_settings
from nexus.infrastructure.db.engine import SessionLocal
from nexus.main import app
from nexus.souls.vision.contracts import Source
from nexus.souls.vision.models import ReconciliationDecision, Team, TeamAlias
from nexus.souls.vision.reconciliation import register_source, resolve_team
from test_vision_apply import apply_via_api, dataset_payload, submit_dataset


client = TestClient(app)


def test_remediation_api_surfaces_items_operation_and_orphans(tmp_path):
    payload = dataset_payload()
    receipt = submit_dataset(tmp_path, payload)

    items = client.get(f"/api/v1/vision/imports/{payload['dataset_id']}/items")
    assert items.status_code == 200
    assert items.json()[0]["validation_state"] == "staged"

    operation_key = f"operation-{uuid4().hex}"
    applied = apply_via_api(tmp_path, payload["dataset_id"], operation_key)
    assert applied.status_code == 200
    assert applied.json()["operation_key"] == operation_key

    operation = client.get(f"/api/v1/vision/operations/{operation_key}")
    assert operation.status_code == 200
    assert operation.json()["state"] == "succeeded"

    denied = client.post("/api/v1/vision/storage/orphans/reconcile")
    assert denied.status_code == 503
    orphans = client.get("/api/v1/vision/storage/orphans")
    assert orphans.status_code == 200
    assert receipt["state"] == "staged"


def test_operator_decision_api_requires_authorization_and_approves():
    settings = get_settings()
    settings.vision_operator_secret = "test-only-secret"
    with SessionLocal.begin() as session:
        source_key = f"source-{uuid4().hex}"
        register_source(
            session,
            Source(
                id=source_key,
                source_type="manual",
                name="Decision Source",
                verification_status="verified",
            ),
        )
        team_a = Team(id=uuid4(), external_id=f"team-{uuid4()}", name="Team A")
        team_b = Team(id=uuid4(), external_id=f"team-{uuid4()}", name="Team B")
        alias = f"Decision Alias {uuid4()}"
        session.add_all(
            [
                team_a,
                team_b,
                TeamAlias(
                    id=uuid4(),
                    team_id=team_a.id,
                    alias=alias,
                    source_id=source_key,
                ),
                TeamAlias(
                    id=uuid4(),
                    team_id=team_b.id,
                    alias=alias,
                    source_id=source_key,
                ),
            ]
        )
        session.flush()
        resolution = resolve_team(
            session,
            submitted_identity=alias,
            source_key=source_key,
        )
        assert resolution.decision_id is not None
        decision_id = resolution.decision_id
    try:
        denied = client.post(
            f"/api/v1/vision/reconciliation-decisions/{decision_id}/approve",
            json={
                "canonical_entity_id": str(team_a.id),
                "confirmation": "APPROVE_RECONCILIATION",
            },
        )
        assert denied.status_code == 401

        approved = client.post(
            f"/api/v1/vision/reconciliation-decisions/{decision_id}/approve",
            headers={"X-Nexus-Operator-Secret": "test-only-secret"},
            json={
                "canonical_entity_id": str(team_a.id),
                "confirmation": "APPROVE_RECONCILIATION",
            },
        )
        assert approved.status_code == 200
        assert approved.json()["decision_state"] == "approved"
        decisions = client.get("/api/v1/vision/reconciliation-decisions")
        assert decisions.status_code == 200
        decision = next(
            item for item in decisions.json() if item["id"] == str(decision_id)
        )
        assert decision["decision_state"] == "approved"
        with SessionLocal() as session:
            assert session.get(ReconciliationDecision, decision_id).actor == "local-operator"
    finally:
        settings.vision_operator_secret = None
