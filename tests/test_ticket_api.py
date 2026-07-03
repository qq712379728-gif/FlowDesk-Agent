from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(monkeypatch, tmp_path: Path) -> TestClient:
    monkeypatch.setenv("FLOWDESK_DB_PATH", str(tmp_path / "tickets.db"))
    return TestClient(app)


def test_post_tickets_success(client: TestClient) -> None:
    response = client.post(
        "/tickets",
        json={
            "user_id": "user-1",
            "title": "VPN not working",
            "description": "Cannot connect from home.",
            "priority": "high",
            "category": "vpn",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["success"] is True
    assert payload["error_code"] is None
    assert payload["data"]["ticket_id"]
    assert payload["data"]["user_id"] == "user-1"
    assert payload["data"]["title"] == "VPN not working"


def test_get_ticket_by_id_success(client: TestClient) -> None:
    created = client.post("/tickets", json={"user_id": "user-1", "title": "Reset password"})
    ticket_id = created.json()["data"]["ticket_id"]

    response = client.get(f"/tickets/{ticket_id}")

    assert response.status_code == 200
    payload = response.json()
    assert payload["success"] is True
    assert payload["data"]["ticket_id"] == ticket_id
    assert payload["data"]["title"] == "Reset password"


def test_get_tickets_by_user_id_success(client: TestClient) -> None:
    client.post("/tickets", json={"user_id": "user-1", "title": "First ticket"})
    client.post("/tickets", json={"user_id": "user-1", "title": "Second ticket"})
    client.post("/tickets", json={"user_id": "user-2", "title": "Other ticket"})

    response = client.get("/tickets", params={"user_id": "user-1"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["success"] is True
    assert isinstance(payload["data"], list)
    assert len(payload["data"]) == 2
    assert {ticket["title"] for ticket in payload["data"]} == {"First ticket", "Second ticket"}


def test_patch_ticket_status_success(client: TestClient) -> None:
    created = client.post("/tickets", json={"user_id": "user-1", "title": "Install software"})
    ticket_id = created.json()["data"]["ticket_id"]

    response = client.patch(f"/tickets/{ticket_id}/status", json={"status": "in_progress"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["success"] is True
    assert payload["data"]["ticket_id"] == ticket_id
    assert payload["data"]["status"] == "in_progress"


def test_get_missing_ticket_returns_success_false(client: TestClient) -> None:
    response = client.get("/tickets/missing-ticket")

    assert response.status_code == 200
    payload = response.json()
    assert payload["success"] is False
    assert payload["data"] is None
    assert payload["error_code"] == "TICKET_NOT_FOUND"
