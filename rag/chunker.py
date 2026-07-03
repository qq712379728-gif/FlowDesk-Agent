from dataclasses import dataclass

from rag.loader import Document


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    source: str
    text: str
    start: int
    end: int


def chunk_document(
    document: Document,
    chunk_size: int = 500,
    overlap: int = 80,
) -> list[Chunk]:
    _validate_chunk_parameters(chunk_size, overlap)

    if not document.text:
        return []

    chunks: list[Chunk] = []
    step = chunk_size - overlap
    start = 0

    while start < len(document.text):
        end = min(start + chunk_size, len(document.text))
        text = document.text[start:end]
        if text:
            chunks.append(
                Chunk(
                    chunk_id=f"{document.source}::chunk-{len(chunks):03d}",
                    source=document.source,
                    text=text,
                    start=start,
                    end=end,
                )
            )

        if end == len(document.text):
            break
        start += step

    return chunks


def chunk_documents(
    documents: list[Document],
    chunk_size: int = 500,
    overlap: int = 80,
) -> list[Chunk]:
    chunks: list[Chunk] = []
    for document in documents:
        chunks.extend(chunk_document(document, chunk_size=chunk_size, overlap=overlap))
    return chunks


def _validate_chunk_parameters(chunk_size: int, overlap: int) -> None:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be greater than or equal to 0 and less than chunk_size")
