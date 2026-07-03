from pathlib import Path

import pytest

from db.database import init_db
from tools import (
    create_ticket_tool,
    get_ticket_tool,
    list_user_tickets_tool,
    update_ticket_status_tool,
)


@pytest.fixture
def db_path(tmp_path: Path) -> str:
    database_path = tmp_path / "tickets.db"
    init_db(str(database_path))
    return str(database_path)


def test_create_ticket_tool_returns_success(db_path: str) -> None:
    result = create_ticket_tool(
        user_id="user-1",
        title="VPN not working",
        description="Cannot connect from home.",
        priority="high",
        category="vpn",
        db_path=db_path,
    )

    assert result["success"] is True
    assert result["error_code"] is None
    assert result["message"]
    assert result["data"]["user_id"] == "user-1"
    assert result["data"]["title"] == "VPN not working"
    assert result["data"]["status"] == "open"


def test_get_ticket_tool_returns_ticket_not_found(db_path: str) -> None:
    result = get_ticket_tool("missing-ticket", db_path=db_path)

    assert result == {
        "success": False,
        "data": None,
        "error_code": "TICKET_NOT_FOUND",
        "message": "Ticket not found.",
    }


def test_create_ticket_tool_empty_title_returns_invalid_title(db_path: str) -> None:
    result = create_ticket_tool("user-1", "   ", db_path=db_path)

    assert result["success"] is False
    assert result["data"] is None
    assert result["error_code"] == "INVALID_TITLE"


def test_update_ticket_status_tool_invalid_status_returns_invalid_status(db_path: str) -> None:
    ticket_result = create_ticket_tool("user-1", "Reset password", db_path=db_path)

    result = update_ticket_status_tool(
        ticket_result["data"]["ticket_id"],
        "waiting",
        db_path=db_path,
    )

    assert result["success"] is False
    assert result["data"] is None
    assert result["error_code"] == "INVALID_STATUS"


def test_list_user_tickets_tool_returns_list(db_path: str) -> None:
    create_ticket_tool("user-1", "First ticket", db_path=db_path)
    create_ticket_tool("user-1", "Second ticket", db_path=db_path)

    result = list_user_tickets_tool("user-1", db_path=db_path)

    assert result["success"] is True
    assert result["error_code"] is None
    assert isinstance(result["data"], list)
    assert len(result["data"]) == 2


def test_update_ticket_status_tool_allows_closed_for_day2(db_path: str) -> None:
    ticket_result = create_ticket_tool("user-1", "Close account ticket", db_path=db_path)

    result = update_ticket_status_tool(
        ticket_result["data"]["ticket_id"],
        "closed",
        db_path=db_path,
    )

    assert result["success"] is True
    assert result["data"]["status"] == "closed"
