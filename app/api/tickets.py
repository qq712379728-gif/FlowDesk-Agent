from __future__ import annotations

from fastapi import APIRouter, Query

from app.schemas import CreateTicketRequest, UpdateTicketStatusRequest
from tools.ticket_tool import (
    create_ticket_tool,
    get_ticket_tool,
    list_user_tickets_tool,
    update_ticket_status_tool,
)

router = APIRouter()


@router.post("/tickets")
def create_ticket(request: CreateTicketRequest) -> dict:
    return create_ticket_tool(
        user_id=request.user_id,
        title=request.title,
        description=request.description,
        priority=request.priority,
        category=request.category,
    )


@router.get("/tickets")
def list_user_tickets(user_id: str = Query(...)) -> dict:
    return list_user_tickets_tool(user_id)


@router.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: str) -> dict:
    return get_ticket_tool(ticket_id)


@router.patch("/tickets/{ticket_id}/status")
def update_ticket_status(ticket_id: str, request: UpdateTicketStatusRequest) -> dict:
    return update_ticket_status_tool(ticket_id, request.status)
