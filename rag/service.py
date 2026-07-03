from dataclasses import dataclass
from pathlib import Path

from rag.chunker import Chunk, chunk_documents
from rag.loader import Document, load_documents
from rag.retriever import SearchResult, SimpleTfidfRetriever

LOW_CONFIDENCE_ANSWER = "知识库中没有找到足够相关的企业 IT 支持信息，无法基于当前资料回答。"
RESPONSE_KEYS = (
    "query",
    "answer",
    "confidence",
    "route_hint",
    "failure_mode",
    "citations",
    "chunks",
)


@dataclass
class RagService:
    documents: list[Document]
    chunks: list[Chunk]
    retriever: SimpleTfidfRetriever

    def query(self, query: str, top_k: int = 3) -> dict:
        results = self.retriever.search(query, top_k=top_k)
        confidence = _confidence_for(results)

        if confidence == "low":
            return _stable_response(
                query=query,
                answer=LOW_CONFIDENCE_ANSWER,
                confidence="low",
                route_hint="unknown",
                failure_mode="no_relevant_context",
                citations=[],
                chunks=[],
            )

        citations = [_citation_from_result(result) for result in results]
        chunks = [_chunk_from_result(result) for result in results]

        return _stable_response(
            query=query,
            answer=_answer_from_results(results),
            confidence=confidence,
            route_hint="support_agent",
            failure_mode=None,
            citations=citations,
            chunks=chunks,
        )

    def list_sources(self) -> list[dict]:
        return [{"source": document.source, "path": document.path} for document in self.documents]


def build_rag_service(kb_dir: str | Path) -> RagService:
    documents = load_documents(kb_dir)
    chunks = chunk_documents(documents)
    return RagService(
        documents=documents,
        chunks=chunks,
        retriever=SimpleTfidfRetriever(chunks),
    )


def _confidence_for(results: list[SearchResult]) -> str:
    if not results:
        return "low"

    top_score = results[0].score
    if top_score >= 0.20:
        return "high"
    if top_score >= 0.08:
        return "medium"
    return "low"


def _citation_from_result(result: SearchResult) -> dict:
    return {
        "source": result.source,
        "chunk_id": result.chunk_id,
        "score": result.score,
        "quote": _quote(result.text),
    }


def _chunk_from_result(result: SearchResult) -> dict:
    return {
        "source": result.source,
        "chunk_id": result.chunk_id,
        "score": result.score,
        "text": result.text,
    }


def _answer_from_results(results: list[SearchResult]) -> str:
    quote = _quote(results[0].text)
    return f"根据知识库，相关资料提到：{quote}"


def _quote(text: str, max_length: int = 120) -> str:
    compact_text = " ".join(text.split())
    if len(compact_text) <= max_length:
        return compact_text
    return f"{compact_text[:max_length]}..."


def _stable_response(
    *,
    query: str,
    answer: str,
    confidence: str,
    route_hint: str,
    failure_mode: str | None,
    citations: list[dict],
    chunks: list[dict],
) -> dict:
    response = {
        "query": query,
        "answer": answer,
        "confidence": confidence,
        "route_hint": route_hint,
        "failure_mode": failure_mode,
        "citations": citations,
        "chunks": chunks,
    }
    return {key: response[key] for key in RESPONSE_KEYS}
