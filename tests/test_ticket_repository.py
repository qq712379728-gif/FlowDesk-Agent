from datetime import datetime
from pathlib import Path

import pytest

from db.database import init_db
from db.ticket_repository import (
    create_ticket,
    get_ticket,
    list_user_tickets,
    update_ticket_status,
)


@pytest.fixture
def db_path(tmp_path: Path) -> str:
    database_path = tmp_path / "tickets.db"
    init_db(str(database_path))
    return str(database_path)


def test_create_ticket_and_get_ticket(db_path: str) -> None:
    ticket = create_ticket(
        user_id="user-1",
        title="VPN not working",
        description="Cannot connect from home.",
        priority="high",
        category="vpn",
        db_path=db_path,
    )

    assert ticket["ticket_id"]
    assert ticket["user_id"] == "user-1"
    assert ticket["title"] == "VPN not working"
    assert ticket["description"] == "Cannot connect from home."
    assert ticket["status"] == "open"
    assert ticket["priority"] == "high"
    assert ticket["category"] == "vpn"
    datetime.fromisoformat(ticket["created_at"])
    datetime.fromisoformat(ticket["updated_at"])

    stored_ticket = get_ticket(ticket["ticket_id"], db_path=db_path)

    assert stored_ticket == ticket


def test_create_ticket_generates_unique_ids(db_path: str) -> None:
    first_ticket = create_ticket("user-1", "First", db_path=db_path)
    second_ticket = create_ticket("user-1", "Second", db_path=db_path)

    assert first_ticket["ticket_id"] != second_ticket["ticket_id"]


def test_list_user_tickets_returns_only_that_users_tickets(db_path: str) -> None:
    first_ticket = create_ticket("user-1", "First", db_path=db_path)
    second_ticket = create_ticket("user-1", "Second", db_path=db_path)
    create_ticket("user-2", "Other user ticket", db_path=db_path)

    tickets = list_user_tickets("user-1", db_path=db_path)

    assert {ticket["ticket_id"] for ticket in tickets} == {
        first_ticket["ticket_id"],
        second_ticket["ticket_id"],
    }
    assert all(ticket["user_id"] == "user-1" for ticket in tickets)


def test_update_ticket_status_updates_and_returns_ticket(db_path: str) -> None:
    ticket = create_ticket("user-1", "Install software", db_path=db_path)

    updated_ticket = update_ticket_status(ticket["ticket_id"], "in_progress", db_path=db_path)

    assert updated_ticket is not None
    assert updated_ticket["status"] == "in_progress"
    datetime.fromisoformat(updated_ticket["updated_at"])
    stored_ticket = get_ticket(ticket["ticket_id"], db_path=db_path)
    assert stored_ticket == updated_ticket


def test_invalid_status_raises_value_error(db_path: str) -> None:
    ticket = create_ticket("user-1", "Reset password", db_path=db_path)

    with pytest.raises(ValueError, match="status"):
        update_ticket_status(ticket["ticket_id"], "waiting", db_path=db_path)


def test_invalid_priority_raises_value_error(db_path: str) -> None:
    with pytest.raises(ValueError, match="priority"):
        create_ticket("user-1", "Reset password", priority="critical", db_path=db_path)


def test_invalid_category_raises_value_error(db_path: str) -> None:
    with pytest.raises(ValueError, match="category"):
        create_ticket("user-1", "Reset password", category="security", db_path=db_path)


def test_missing_ticket_id_returns_none(db_path: str) -> None:
    assert get_ticket("missing-ticket", db_path=db_path) is None
    assert update_ticket_status("missing-ticket", "closed", db_path=db_path) is None
