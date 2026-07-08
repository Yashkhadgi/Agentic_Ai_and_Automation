"""
tools/ticket_tools.py — Simple tool functions the AI agents can call.

These are plain Python functions. The BaseAgent parses the AI's text output
to detect tool calls and dispatches here.

Tool call format the AI is trained to produce:
    TOOL_CALL: create_ticket | subject="..." | description="..." | priority="medium"
    TOOL_CALL: search_ticket | ticket_id=5
    TOOL_CALL: update_ticket_status | ticket_id=5 | status="resolved"
"""

from database import db
from models.ticket import Ticket


def create_ticket(user_id: int, subject: str, description: str,
                  priority: str = "medium", category: str = None) -> dict:
    """
    Create a new support ticket in the database.

    Args:
        user_id:     ID of the user creating the ticket.
        subject:     Short title.
        description: Full description of the issue.
        priority:    low | medium | high | urgent
        category:    Optional category tag.

    Returns:
        Dict with the new ticket data or an error message.
    """
    try:
        ticket = Ticket(
            user_id=user_id,
            subject=subject,
            description=description,
            priority=priority,
            category=category,
        )
        db.session.add(ticket)
        db.session.commit()
        return {
            "success": True,
            "message": f"Ticket #{ticket.id} created successfully.",
            "ticket": ticket.to_dict(),
        }
    except Exception as e:
        db.session.rollback()
        return {"success": False, "error": str(e)}


def search_ticket(ticket_id: int = None, user_id: int = None) -> dict:
    """
    Look up a ticket by its ID, or all tickets for a user.

    Args:
        ticket_id: (Optional) Specific ticket to fetch.
        user_id:   (Optional) Get all tickets for this user.

    Returns:
        Dict with found ticket(s) or an error message.
    """
    try:
        if ticket_id:
            ticket = Ticket.query.get(ticket_id)
            if not ticket:
                return {"success": False, "error": f"Ticket #{ticket_id} not found."}
            return {"success": True, "ticket": ticket.to_dict()}

        if user_id:
            tickets = Ticket.query.filter_by(user_id=user_id).all()
            return {
                "success": True,
                "count": len(tickets),
                "tickets": [t.to_dict() for t in tickets],
            }

        return {"success": False, "error": "Provide ticket_id or user_id."}
    except Exception as e:
        return {"success": False, "error": str(e)}


def update_ticket_status(ticket_id: int, status: str) -> dict:
    """
    Update the status of a ticket.

    Args:
        ticket_id: The ticket to update.
        status:    New status: open | in_progress | resolved | closed

    Returns:
        Dict confirming the update or an error message.
    """
    valid_statuses = {"open", "in_progress", "resolved", "closed"}
    if status not in valid_statuses:
        return {
            "success": False,
            "error": f"Invalid status '{status}'. Must be one of: {valid_statuses}",
        }

    try:
        ticket = Ticket.query.get(ticket_id)
        if not ticket:
            return {"success": False, "error": f"Ticket #{ticket_id} not found."}

        old_status = ticket.status
        ticket.status = status
        db.session.commit()

        return {
            "success": True,
            "message": f"Ticket #{ticket_id} status updated: {old_status} → {status}",
            "ticket": ticket.to_dict(),
        }
    except Exception as e:
        db.session.rollback()
        return {"success": False, "error": str(e)}
