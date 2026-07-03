from __future__ import annotations

from pydantic import BaseModel


class CreateTicketRequest(BaseModel):
    user_id: str
    title: str
    description: str = ""
    priority: str = "medium"
    category: str = "other"


class UpdateTicketStatusRequest(BaseModel):
    status: str
