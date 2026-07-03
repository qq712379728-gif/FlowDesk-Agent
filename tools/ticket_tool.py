from __future__ import annotations

from db import ticket_repository

ToolData = dict | list | None
ToolResult = dict[str, bool | ToolData | str | None]
TICKET_TOOL_ERROR_CODES = {
    "INVALID_USER_ID",
    "INVALID_TITLE",
    "INVALID_STATUS",
    "INVALID_PRIORITY",
    "INVALID_CATEGORY",
    "TICKET_NOT_FOUND",
    "INTERNAL_ERROR",
    # Reserved for Day6 approval gate and future unsupported tool actions.
    "APPROVAL_REQUIRED",
    "UNSUPPORTED_OPERATION",
}


def create_ticket_tool(
    user_id: str,
    title: str,
    description: str = "",
    priority: str = "medium",
    category: str = "other",
    db_path: str | None = None,
) -> ToolResult:
    if _is_blank(user_id):
        return _failure("INVALID_USER_ID", "User id is required.")
    if _is_blank(title):
        return _failure("INVALID_TITLE", "Title is required.")

    try:
        ticket = ticket_repository.create_ticket(
            user_id=user_id,
            title=title,
            description=description,
            priority=priority,
            category=category,
            db_path=db_path,
        )
    except ValueError as error:
        return _validation_failure(error)
    except Exception:
        return _failure("INTERNAL_ERROR", "Internal error while creating ticket.")

    return _success(ticket, "Ticket created.")


def get_ticket_tool(ticket_id: str, db_path: str | None = None) -> ToolResult:
    try:
        ticket = ticket_repository.get_ticket(ticket_id, db_path=db_path)
    except Exception:
        return _failure("INTERNAL_ERROR", "Internal error while getting ticket.")

    if ticket is None:
        return _failure("TICKET_NOT_FOUND", "Ticket not found.")

    return _success(ticket, "Ticket found.")


def list_user_tickets_tool(user_id: str, db_path: str | None = None) -> ToolResult:
    if _is_blank(user_id):
        return _failure("INVALID_USER_ID", "User id is required.")

    try:
        tickets = ticket_repository.list_user_tickets(user_id, db_path=db_path)
    except Exception:
        return _failure("INTERNAL_ERROR", "Internal error while listing tickets.")

    return _success(tickets, "Tickets listed.")


def update_ticket_status_tool(
    ticket_id: str,
    status: str,
    db_path: str | None = None,
) -> ToolResult:
    try:
        # Day2 allows closing tickets. Day6 will route closed as a high-risk
        # operation through the approval gate before repository mutation.
        ticket = ticket_repository.update_ticket_status(ticket_id, status, db_path=db_path)
    except ValueError as error:
        return _validation_failure(error)
    except Exception:
        return _failure("INTERNAL_ERROR", "Internal error while updating ticket status.")

    if ticket is None:
        return _failure("TICKET_NOT_FOUND", "Ticket not found.")

    return _success(ticket, "Ticket status updated.")


def _success(data: ToolData, message: str) -> ToolResult:
    return {
        "success": True,
        "data": data,
        "error_code": None,
        "message": message,
    }


def _failure(error_code: str, message: str) -> ToolResult:
    return {
        "success": False,
        "data": None,
        "error_code": error_code,
        "message": message,
    }


def _validation_failure(error: ValueError) -> ToolResult:
    message = str(error).lower()
    if "status" in message:
        return _failure("INVALID_STATUS", "Invalid status.")
    if "priority" in message:
        return _failure("INVALID_PRIORITY", "Invalid priority.")
    if "category" in message:
        return _failure("INVALID_CATEGORY", "Invalid category.")
    return _failure("INTERNAL_ERROR", "Internal validation error.")


def _is_blank(value: str) -> bool:
    return not isinstance(value, str) or not value.strip()
