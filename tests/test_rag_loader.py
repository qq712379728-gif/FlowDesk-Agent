from pathlib import Path

from rag.loader import Document, load_documents


def test_load_documents_from_sample_kb() -> None:
    documents = load_documents(Path("data/knowledge_base"))

    assert [document.source for document in documents] == [
        "account_password.md",
        "permission_request.md",
        "software_install.md",
        "vpn.md",
    ]
    assert all(isinstance(document, Document) for document in documents)
    assert all(document.path.endswith(document.source) for document in documents)
    assert all(document.text.strip() for document in documents)


def test_load_documents_ignores_non_text_files(tmp_path: Path) -> None:
    (tmp_path / "beta.txt").write_text("text file", encoding="utf-8")
    (tmp_path / "alpha.md").write_text("markdown file", encoding="utf-8")
    (tmp_path / "empty.md").write_text("", encoding="utf-8")
    (tmp_path / "ignored.pdf").write_bytes(b"%PDF-1.4")
    (tmp_path / "ignored.json").write_text('{"text": "not loaded"}', encoding="utf-8")

    documents = load_documents(tmp_path)

    assert [document.source for document in documents] == ["alpha.md", "beta.txt"]
    assert [document.text for document in documents] == ["markdown file", "text file"]


def test_load_documents_missing_dir_returns_empty_list(tmp_path: Path) -> None:
    missing_dir = tmp_path / "missing"

    assert load_documents(missing_dir) == []
