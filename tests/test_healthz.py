from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_healthz_status_code() -> None:
    response = client.get("/healthz")
    assert response.status_code == 200


def test_healthz_payload() -> None:
    response = client.get("/healthz")
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "flowdesk-agent"
    assert data["version"] == "0.1.0"
