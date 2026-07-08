"""
routes/chat_routes.py — AI chat and ticket AI endpoints.

POST /api/chat                        — Chat with your role's agent
POST /api/chat/summarize/<ticket_id>  — AI summary of a ticket
POST /api/chat/reply/<ticket_id>      — AI draft reply for a ticket
DELETE /api/chat/history              — Clear your chat history
GET  /api/chat/history                — Get your chat history
"""

from flask import Blueprint, request, jsonify

from models.conversation import Conversation
from database import db
from auth.decorators import token_required, role_required
from services.agent_service import chat_with_agent, summarize_ticket, generate_reply
from models.ticket import Ticket
from config import Config

chat_bp = Blueprint("chat", __name__, url_prefix="/api/chat")


@chat_bp.route("", methods=["POST"])
@token_required
def chat(current_user):
    """
    Send a message to the AI agent assigned to your role.

    The agent is selected automatically based on the user's JWT role:
      - customer      → CustomerSupportAgent
      - support_agent → SupportAssistantAgent
      - admin         → AdminAssistantAgent

    Body (JSON):
        message : str  (required)

    Returns:
        JSON with the agent's response.
    """
    data = request.get_json()
    if not data or not data.get("message"):
        return jsonify({"error": "'message' field is required."}), 400

    message = data["message"].strip()
    if not message:
        return jsonify({"error": "Message cannot be empty."}), 400

    print(f"\n💬 [{current_user.role.upper()}] {current_user.name}: {message}")

    response = chat_with_agent(
        user_id=current_user.id,
        role=current_user.role,
        message=message,
    )

    print(f"🤖 Agent Response: {response[:100]}...")

    return jsonify({
        "agent_type": _get_agent_type(current_user.role),
        "user_message": message,
        "response": response,
    }), 200


@chat_bp.route("/summarize/<int:ticket_id>", methods=["POST"])
@token_required
@role_required(Config.ROLE_AGENT, Config.ROLE_ADMIN)
def summarize(current_user, ticket_id):
    """
    Generate an AI summary for a specific ticket.
    Available to: support_agent, admin

    The summary is also saved to ticket.ai_summary for future reference.
    """
    ticket = Ticket.query.get(ticket_id)
    if not ticket:
        return jsonify({"error": f"Ticket #{ticket_id} not found."}), 404

    summary = summarize_ticket(ticket_id=ticket_id, requester_role=current_user.role)

    # Save the summary back to the ticket
    ticket.ai_summary = summary
    db.session.commit()

    return jsonify({
        "ticket_id": ticket_id,
        "summary": summary,
    }), 200


@chat_bp.route("/reply/<int:ticket_id>", methods=["POST"])
@token_required
@role_required(Config.ROLE_AGENT, Config.ROLE_ADMIN)
def suggest_reply(current_user, ticket_id):
    """
    Generate an AI-drafted reply for a specific ticket.
    Available to: support_agent, admin

    The suggested reply is saved to ticket.ai_suggested_reply.
    """
    ticket = Ticket.query.get(ticket_id)
    if not ticket:
        return jsonify({"error": f"Ticket #{ticket_id} not found."}), 404

    reply = generate_reply(ticket_id=ticket_id)

    # Save the suggested reply to the ticket
    ticket.ai_suggested_reply = reply
    db.session.commit()

    return jsonify({
        "ticket_id": ticket_id,
        "suggested_reply": reply,
    }), 200


@chat_bp.route("/history", methods=["GET"])
@token_required
def get_history(current_user):
    """
    Get the current user's conversation history with their agent.

    Optional query param: ?agent_type=customer_support
    """
    agent_type = request.args.get("agent_type")

    query = Conversation.query.filter_by(user_id=current_user.id)
    if agent_type:
        query = query.filter_by(agent_type=agent_type)

    messages = query.order_by(Conversation.timestamp.asc()).all()

    return jsonify({
        "user_id": current_user.id,
        "count": len(messages),
        "history": [m.to_dict() for m in messages],
    }), 200


@chat_bp.route("/history", methods=["DELETE"])
@token_required
def clear_history(current_user):
    """
    Clear the current user's conversation history.
    Optional query param: ?agent_type=customer_support
    """
    agent_type = request.args.get("agent_type")

    query = Conversation.query.filter_by(user_id=current_user.id)
    if agent_type:
        query = query.filter_by(agent_type=agent_type)

    deleted = query.delete()
    db.session.commit()

    return jsonify({
        "message": f"Cleared {deleted} message(s) from history.",
    }), 200


# ── Helpers ───────────────────────────────────────────────────────────────────

def _get_agent_type(role: str) -> str:
    mapping = {
        Config.ROLE_CUSTOMER: "customer_support",
        Config.ROLE_AGENT: "support_assistant",
        Config.ROLE_ADMIN: "admin_assistant",
    }
    return mapping.get(role, "unknown")
