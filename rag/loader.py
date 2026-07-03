from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Document:
    source: str
    path: str
    text: str


def load_documents(kb_dir: str | Path) -> list[Document]:
    base_dir = Path(kb_dir)
    if not base_dir.is_dir():
        return []

    documents: list[Document] = []
    for path in sorted(base_dir.iterdir(), key=lambda item: item.name):
        if not path.is_file() or path.suffix.lower() not in {".md", ".txt"}:
            continue

        text = path.read_text(encoding="utf-8")
        if not text.strip():
            continue

        documents.append(Document(source=path.name, path=str(path), text=text))

    return documents
