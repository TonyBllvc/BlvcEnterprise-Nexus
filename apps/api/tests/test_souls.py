from fastapi.testclient import TestClient
from nexus.main import app
client=TestClient(app)

def test_soul_registry():
    response=client.get("/api/v1/platform/souls")
    assert response.status_code==200
    assert len(response.json())==5

def test_active_vision():
    souls=client.get("/api/v1/platform/souls").json()
    vision=next(soul for soul in souls if soul["id"]=="blvc-vision")
    assert vision["status"]=="active"
    assert vision["engine"]=="CourtVision"

def test_liveness():
    assert client.get("/health/live").json()=={"status":"alive"}

def test_audio_defaults_disabled():
    settings=client.get("/api/v1/platform/notification-audio").json()
    assert all(value["enabled"] is False for value in settings.values())
