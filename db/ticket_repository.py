from __future__ import annotations

from datetime import UTC, datetime
from sqlite3 import Row
from uuid import uuid4

from db.database import get_connection, init_db

VALID_STATUSES = {"open", "in_progress", "resolved", "closed"}
VALID_PRIORITIES = {"low", "medium", "high", "urgent"}
VALID_CATEGORIES = {"vpn", "account", "software", "hardware", "permission", "other"}


def create_ticket(
    user_id: str,
    title: str,
    description: str = "",
    priority: str = "medium",
    category: str = "other",
    db_path: str | None = None,
) -> dict:
    _validate_value(priority, VALID_PRIORITIES, "priority")
    _validate_value(category, VALID_CATEGORIES, "category")
    init_db(db_path)

    now = _now_iso()
    ticket = {
        "ticket_id": f"TCK-{uuid4().hex}",
        "user_id": user_id,
        "title": title,
        "description": description,
        "status": "open",
        "priority": priority,
        "category": category,
        "created_at": now,
        "updated_at": now,
    }

    connection = get_connection(db_path)
    try:
        connection.execute(
            """
            INSERT INTO tickets (
                ticket_id,
                user_id,
                title,
                description,
                status,
                priority,
                category,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                ticket["ticket_id"],
                ticket["user_id"],
                ticket["title"],
                ticket["description"],
                ticket["status"],
                ticket["priority"],
                ticket["category"],
                ticket["created_at"],
                ticket["updated_at"],
            ),
        )
        connection.commit()
    finally:
        connection.close()

    return ticket


def get_ticket(ticket_id: str, db_path: str | None = None) -> dict | None:
    init_db(db_path)

    connection = get_connection(db_path)
    try:
        row = connection.execute(
            """
            SELECT
                ticket_id,
                user_id,
                title,
                description,
                status,
                priority,
                category,
                created_at,
                updated_at
            FROM tickets
            WHERE ticket_id = ?
            """,
            (ticket_id,),
        ).fetchone()
    finally:
        connection.close()

    return _row_to_dict(row)


def list_user_tickets(user_id: str, db_path: str | None = None) -> list[dict]:
    init_db(db_path)

    connection = get_connection(db_path)
    try:
        rows = connection.execute(
            """
            SELECT
                ticket_id,
                user_id,
                title,
                description,
                status,
                priority,
                category,
                created_at,
                updated_at
            FROM tickets
            WHERE user_id = ?
            ORDER BY created_at ASC, ticket_id ASC
            """,
            (user_id,),
        ).fetchall()
    finally:
        connection.close()

    return [dict(row) for row in rows]


def update_ticket_status(
    ticket_id: str,
    status: str,
    db_path: str | None = None,
) -> dict | None:
    _validate_value(status, VALID_STATUSES, "status")
    init_db(db_path)

    connection = get_connection(db_path)
    try:
        result = connection.execute(
            """
            UPDATE tickets
            SET status = ?, updated_at = ?
            WHERE ticket_id = ?
            """,
            (status, _now_iso(), ticket_id),
        )
        connection.commit()
    finally:
        connection.close()

    if result.rowcount == 0:
        return None

    return get_ticket(ticket_id, db_path=db_path)


def _validate_value(value: str, allowed_values: set[str], field_name: str) -> None:
    if value not in allowed_values:
        allowed = ", ".join(sorted(allowed_values))
        raise ValueError(f"Invalid {field_name}: {value}. Expected one of: {allowed}")


def _now_iso() -> str:
    return datetime.now(UTC).isoformat(timespec="microseconds")


def _row_to_dict(row: Row | None) -> dict | None:
    if row is None:
        return None
    return dict(row)
