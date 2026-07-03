from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from db.database import get_connection, init_db  # noqa: E402

DEFAULT_DB_PATH = "data/tickets.db"
DEFAULT_SEED_FILE = "data/seed_tickets.json"
REQUIRED_FIELDS = {
    "ticket_id",
    "user_id",
    "title",
    "description",
    "status",
    "priority",
    "category",
    "created_at",
    "updated_at",
}


def seed_tickets(db_path: str = DEFAULT_DB_PATH, seed_file: str = DEFAULT_SEED_FILE) -> int:
    tickets = _load_seed_tickets(seed_file)
    init_db(db_path)

    inserted_count = 0
    with get_connection(db_path) as connection:
        for ticket in tickets:
            _validate_ticket(ticket)
            result = connection.execute(
                """
                INSERT OR IGNORE INTO tickets (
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
            inserted_count += result.rowcount
        connection.commit()

    return inserted_count


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed FlowDesk ticket samples into SQLite.")
    parser.add_argument("--db-path", default=DEFAULT_DB_PATH)
    parser.add_argument("--seed-file", default=DEFAULT_SEED_FILE)
    args = parser.parse_args()

    inserted_count = seed_tickets(db_path=args.db_path, seed_file=args.seed_file)
    print(f"Seeded {inserted_count} ticket(s) into {args.db_path}")


def _load_seed_tickets(seed_file: str) -> list[dict[str, Any]]:
    seed_path = Path(seed_file)
    with seed_path.open(encoding="utf-8") as file:
        tickets = json.load(file)

    if not isinstance(tickets, list):
        raise ValueError("Seed file must contain a list of tickets.")
    return tickets


def _validate_ticket(ticket: dict[str, Any]) -> None:
    missing_fields = REQUIRED_FIELDS - set(ticket)
    if missing_fields:
        missing = ", ".join(sorted(missing_fields))
        raise ValueError(f"Seed ticket is missing required field(s): {missing}")


if __name__ == "__main__":
    main()
