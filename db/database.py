from __future__ import annotations

import os
import sqlite3
from pathlib import Path

FLOWDESK_DB_PATH_ENV = "FLOWDESK_DB_PATH"
DEFAULT_DB_PATH = "data/tickets.db"


def get_db_path() -> str:
    return os.environ.get(FLOWDESK_DB_PATH_ENV, str(DEFAULT_DB_PATH))


def get_connection(db_path: str | None = None) -> sqlite3.Connection:
    resolved_path = db_path or get_db_path()
    Path(resolved_path).expanduser().parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(resolved_path)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(db_path: str | None = None) -> None:
    with get_connection(db_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tickets (
                ticket_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                status TEXT NOT NULL,
                priority TEXT NOT NULL,
                category TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        connection.commit()
