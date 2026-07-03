import json
from pathlib import Path

from db.ticket_repository import list_user_tickets
from scripts.seed_tickets import seed_tickets


def test_seed_file_contains_five_it_support_samples() -> None:
    seed_file = Path("data") / "seed_tickets.json"

    tickets = json.loads(seed_file.read_text(encoding="utf-8"))

    assert len(tickets) == 5
    combined_text = "\n".join(
        f"{ticket['title']} {ticket['description']} {ticket['category']}" for ticket in tickets
    )
    assert "VPN" in combined_text
    assert "密码" in combined_text
    assert "软件" in combined_text
    assert "权限" in combined_text
    assert "硬件" in combined_text


def test_seed_tickets_writes_data_to_temp_database(tmp_path: Path) -> None:
    db_path = tmp_path / "tickets.db"
    seed_file = Path("data") / "seed_tickets.json"

    inserted_count = seed_tickets(db_path=str(db_path), seed_file=str(seed_file))

    tickets = list_user_tickets("seed-user-vpn", db_path=str(db_path))
    assert inserted_count == 5
    assert len(tickets) == 1
    assert tickets[0]["title"] == "VPN 无法连接"


def test_seed_tickets_can_run_more_than_once(tmp_path: Path) -> None:
    db_path = tmp_path / "tickets.db"
    seed_file = Path("data") / "seed_tickets.json"

    first_count = seed_tickets(db_path=str(db_path), seed_file=str(seed_file))
    second_count = seed_tickets(db_path=str(db_path), seed_file=str(seed_file))

    tickets = list_user_tickets("seed-user-vpn", db_path=str(db_path))
    assert first_count == 5
    assert second_count == 0
    assert len(tickets) == 1
