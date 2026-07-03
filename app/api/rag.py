from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel

from rag.service import build_rag_service

DEFAULT_KB_DIR = Path("data/knowledge_base")

router = APIRouter()
rag_service = build_rag_service(DEFAULT_KB_DIR)


class RagQueryRequest(BaseModel):
    query: str
    top_k: int = 3


@router.post("/rag/query")
def query_rag(request: RagQueryRequest) -> dict:
    return rag_service.query(query=request.query, top_k=request.top_k)


@router.get("/rag/sources")
def list_rag_sources() -> list[dict]:
    return rag_service.list_sources()
