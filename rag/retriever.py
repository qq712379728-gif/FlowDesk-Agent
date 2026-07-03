import math
import re
from collections import Counter
from dataclasses import dataclass

from rag.chunker import Chunk


@dataclass(frozen=True)
class SearchResult:
    chunk_id: str
    source: str
    text: str
    score: float


class SimpleTfidfRetriever:
    def __init__(self, chunks: list[Chunk]):
        self._chunks = chunks
        self._idf = _build_idf(chunks)
        self._vectors = [_tfidf_vector(_tokenize(chunk.text), self._idf) for chunk in chunks]
        self._norms = [_vector_norm(vector) for vector in self._vectors]

    def search(self, query: str, top_k: int = 3) -> list[SearchResult]:
        if not query.strip() or top_k <= 0:
            return []

        query_vector = _tfidf_vector(_tokenize(query), self._idf)
        query_norm = _vector_norm(query_vector)
        if query_norm == 0:
            return []

        results: list[SearchResult] = []
        for chunk, vector, norm in zip(self._chunks, self._vectors, self._norms, strict=True):
            if norm == 0:
                continue
            score = _cosine_similarity(query_vector, query_norm, vector, norm)
            if score <= 0:
                continue
            results.append(
                SearchResult(
                    chunk_id=chunk.chunk_id,
                    source=chunk.source,
                    text=chunk.text,
                    score=score,
                )
            )

        results.sort(key=lambda result: (-result.score, result.source, result.chunk_id))
        return results[:top_k]


def _tokenize(text: str) -> list[str]:
    raw_tokens = re.findall(r"[a-z0-9]+|[\u4e00-\u9fff]+", text.lower())
    tokens: list[str] = []

    for token in raw_tokens:
        if re.fullmatch(r"[\u4e00-\u9fff]+", token):
            # Chinese text has no reliable whitespace boundaries here, so use overlapping 2-grams.
            tokens.extend(token[index : index + 2] for index in range(len(token) - 1))
        else:
            tokens.append(token)

    return [token for token in tokens if token]


def _build_idf(chunks: list[Chunk]) -> dict[str, float]:
    document_frequency: Counter[str] = Counter()
    for chunk in chunks:
        document_frequency.update(set(_tokenize(chunk.text)))

    chunk_count = len(chunks)
    return {
        token: math.log((chunk_count + 1) / (frequency + 1)) + 1
        for token, frequency in document_frequency.items()
    }


def _tfidf_vector(tokens: list[str], idf: dict[str, float]) -> dict[str, float]:
    term_frequency = Counter(token for token in tokens if token in idf)
    return {token: frequency * idf[token] for token, frequency in term_frequency.items()}


def _vector_norm(vector: dict[str, float]) -> float:
    return math.sqrt(sum(value * value for value in vector.values()))


def _cosine_similarity(
    left: dict[str, float],
    left_norm: float,
    right: dict[str, float],
    right_norm: float,
) -> float:
    dot = sum(value * right.get(token, 0.0) for token, value in left.items())
    return dot / (left_norm * right_norm)
