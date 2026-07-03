from __future__ import annotations

import logging

from fastapi import FastAPI

from app.api import tickets_router
from app.api.rag import router as rag_router

SERVICE_NAME = "flowdesk-agent"
VERSION = "0.1.0"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="FlowDesk-Agent",
    version=VERSION,
    description="企业 IT 支持系统的最小后端骨架。",
)
app.include_router(tickets_router)
app.include_router(rag_router)


@app.on_event("startup")
def on_startup() -> None:
    logger.info("starting service=%s version=%s", SERVICE_NAME, VERSION)


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {
        "status": "ok",
        "service": SERVICE_NAME,
        "version": VERSION,
    }
