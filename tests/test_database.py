from pathlib import Path

from db.database import get_connection, get_db_path, init_db


def test_get_db_path_defaults_to_data_tickets_db(monkeypatch) -> None:
    monkeypatch.delenv("FLOWDESK_DB_PATH", raising=False)

    assert get_db_path() == "data/tickets.db"


def test_get_db_path_uses_environment_override(monkeypatch, tmp_path: Path) -> None:
    db_path = tmp_path / "tickets.db"
    monkeypatch.setenv("FLOWDESK_DB_PATH", str(db_path))

    assert get_db_path() == str(db_path)


def test_get_connection_returns_sqlite_connection(tmp_path: Path) -> None:
    db_path = tmp_path / "tickets.db"

    with get_connection(str(db_path)) as connection:
        result = connection.execute("SELECT 1").fetchone()

    assert result[0] == 1


def test_init_db_creates_tickets_table(tmp_path: Path) -> None:
    db_path = tmp_path / "tickets.db"

    init_db(str(db_path))

    with get_connection(str(db_path)) as connection:
        table = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'tickets'"
        ).fetchone()

    assert table is not None


def test_init_db_creates_parent_directory(tmp_path: Path) -> None:
    db_path = tmp_path / "nested" / "tickets.db"

    init_db(str(db_path))

    assert db_path.exists()
