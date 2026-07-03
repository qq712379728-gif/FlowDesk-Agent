import pytest

from rag.chunker import Chunk, chunk_document, chunk_documents
from rag.loader import Document


def test_short_document_returns_one_chunk() -> None:
    document = Document(source="short.md", path="data/knowledge_base/short.md", text="短文档内容")

    chunks = chunk_document(document, chunk_size=500, overlap=80)

    assert chunks == [
        Chunk(
            chunk_id="short.md::chunk-000",
            source="short.md",
            text="短文档内容",
            start=0,
            end=5,
        )
    ]


def test_long_document_returns_multiple_chunks() -> None:
    document = Document(source="long.md", path="data/knowledge_base/long.md", text="abcdefghij")

    chunks = chunk_document(document, chunk_size=4, overlap=1)

    assert [(chunk.start, chunk.end, chunk.text) for chunk in chunks] == [
        (0, 4, "abcd"),
        (3, 7, "defg"),
        (6, 10, "ghij"),
    ]
    assert all(chunk.text for chunk in chunks)


def test_chunk_ids_are_stable() -> None:
    documents = [
        Document(source="a.md", path="data/knowledge_base/a.md", text="abcdef"),
        Document(source="b.txt", path="data/knowledge_base/b.txt", text="uvwxyz"),
    ]

    chunks = chunk_documents(documents, chunk_size=3, overlap=1)

    assert [chunk.chunk_id for chunk in chunks] == [
        "a.md::chunk-000",
        "a.md::chunk-001",
        "a.md::chunk-002",
        "b.txt::chunk-000",
        "b.txt::chunk-001",
        "b.txt::chunk-002",
    ]


def test_invalid_chunk_parameters_raise_value_error() -> None:
    document = Document(source="invalid.md", path="data/knowledge_base/invalid.md", text="content")

    with pytest.raises(ValueError, match="chunk_size"):
        chunk_document(document, chunk_size=0, overlap=0)

    with pytest.raises(ValueError, match="overlap"):
        chunk_document(document, chunk_size=5, overlap=-1)

    with pytest.raises(ValueError, match="overlap"):
        chunk_document(document, chunk_size=5, overlap=5)
