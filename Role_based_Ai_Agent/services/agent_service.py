"""
services/agent_service.py — Routes chat requests to the correct agent
based on the user's role.

Also provides convenience methods for summarization and reply generation
that the ticket routes use.
"""

from config import Config
from agents.customer_support_agent import CustomerSupportAgent
from agents.support_assistant_agent import SupportAssistantAgent
from agents.admin_assistant_agent import AdminAssistantAgent
from models.ticket import Ticket


def get_agent_for_role(role: str):
    """
    Factory: return the right agent instance for a given role.

    Raises ValueError for unknown roles.
    """
    if role == Config.ROLE_CUSTOMER:
        return CustomerSupportAgent()
    elif role == Config.ROLE_AGENT:
        return SupportAssistantAgent()
    elif role == Config.ROLE_ADMIN:
        return AdminAssistantAgent()
    else:
        raise ValueError(f"Unknown role: {role}")


def chat_with_agent(user_id: int, role: str, message: str) -> str:
    """
    Send a message to the appropriate agent and return the response.

    Args:
        user_id: The ID of the current user.
        role:    The user's role (determines which agent is used).
        message: The user's chat message.

    Returns:
        Agent's response as a string.
    """
    agent = get_agent_for_role(role)
    return agent.chat(user_id=user_id, user_message=message)


def summarize_ticket(ticket_id: int, requester_role: str) -> str:
    """
    Use the Support Assistant or Admin agent to summarize a ticket.

    Args:
        ticket_id:       The ticket to summarize.
        requester_role:  Role of the person requesting — determines agent.

    Returns:
        AI-generated summary string.
    """
    ticket = Ticket.query.get(ticket_id)
    if not ticket:
        return f"Ticket #{ticket_id} not found."

    # Use a system-level user_id (0) so this doesn't pollute any user's memory
    if requester_role == Config.ROLE_ADMIN:
        agent = AdminAssistantAgent()
    else:
        agent = SupportAssistantAgent()

    prompt = (
        f"Please summarize the following support ticket into 3-5 bullet points:\n\n"
        f"Subject: {ticket.subject}\n"
        f"Description: {ticket.description}\n"
        f"Status: {ticket.status}\n"
        f"Priority: {ticket.priority}\n"
        f"Category: {ticket.category or 'Not specified'}"
    )

    return agent.chat(user_id=0, user_message=prompt)


def generate_reply(ticket_id: int) -> str:
    """
    Use the Support Assistant agent to draft a customer reply for a ticket.

    Args:
        ticket_id: The ticket to generate a reply for.

    Returns:
        AI-generated reply draft string.
    """
    ticket = Ticket.query.get(ticket_id)
    if not ticket:
        return f"Ticket #{ticket_id} not found."

    agent = SupportAssistantAgent()

    prompt = (
        f"Draft a professional, empathetic reply to a customer for the following ticket.\n"
        f"The reply will be reviewed by a human agent before sending.\n\n"
        f"Ticket Subject: {ticket.subject}\n"
        f"Customer's Description: {ticket.description}\n"
        f"Current Status: {ticket.status}\n"
        f"Priority: {ticket.priority}"
    )

    return agent.chat(user_id=0, user_message=prompt)
