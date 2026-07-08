"""
services/analytics_service.py — Admin analytics queries.

Returns aggregated statistics about tickets and users.
No AI involved here — pure database queries.
"""

from sqlalchemy import func
from database import db
from models.ticket import Ticket
from models.user import User
from models.conversation import Conversation


def get_ticket_stats() -> dict:
    """
    Return platform-wide ticket statistics.

    Returns:
        Dict with counts broken down by status and priority.
    """
    # Total tickets
    total = Ticket.query.count()

    # By status
    status_counts = dict(
        db.session.query(Ticket.status, func.count(Ticket.id))
        .group_by(Ticket.status)
        .all()
    )

    # By priority
    priority_counts = dict(
        db.session.query(Ticket.priority, func.count(Ticket.id))
        .group_by(Ticket.priority)
        .all()
    )

    # By category
    category_counts = dict(
        db.session.query(Ticket.category, func.count(Ticket.id))
        .group_by(Ticket.category)
        .all()
    )

    return {
        "total_tickets": total,
        "by_status": status_counts,
        "by_priority": priority_counts,
        "by_category": category_counts,
    }


def get_user_stats() -> dict:
    """
    Return platform-wide user statistics.

    Returns:
        Dict with user counts by role.
    """
    total = User.query.count()
    role_counts = dict(
        db.session.query(User.role, func.count(User.id))
        .group_by(User.role)
        .all()
    )

    return {
        "total_users": total,
        "by_role": role_counts,
    }


def get_recent_tickets(limit: int = 10) -> list:
    """
    Return the most recently created tickets.

    Args:
        limit: Max number of tickets to return (default 10).

    Returns:
        List of ticket dicts sorted by created_at descending.
    """
    tickets = (
        Ticket.query
        .order_by(Ticket.created_at.desc())
        .limit(limit)
        .all()
    )
    return [t.to_dict() for t in tickets]


def get_conversation_stats() -> dict:
    """
    Return statistics about AI agent usage.

    Returns:
        Dict with message counts per agent type.
    """
    agent_counts = dict(
        db.session.query(Conversation.agent_type, func.count(Conversation.id))
        .group_by(Conversation.agent_type)
        .all()
    )

    total_messages = Conversation.query.count()

    return {
        "total_messages": total_messages,
        "by_agent": agent_counts,
    }
