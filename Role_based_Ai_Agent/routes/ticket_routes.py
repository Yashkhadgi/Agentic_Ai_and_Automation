"""
routes/ticket_routes.py — CRUD endpoints for support tickets.

GET    /api/tickets          — List tickets (customers see own; agents/admins see all)
POST   /api/tickets          — Create a new ticket
GET    /api/tickets/<id>     — Get a single ticket
PUT    /api/tickets/<id>     — Update a ticket (agents/admins only)
DELETE /api/tickets/<id>     — Delete a ticket (admins only)
"""

from flask import Blueprint, request, jsonify

from database import db
from models.ticket import Ticket
from auth.decorators import token_required, role_required
from config import Config

ticket_bp = Blueprint("tickets", __name__, url_prefix="/api/tickets")


@ticket_bp.route("", methods=["GET"])
@token_required
def list_tickets(current_user):
    """
    - Customers: see only their own tickets.
    - Support agents and admins: see all tickets.
    Optional query param: ?status=open&priority=high
    """
    query = Ticket.query

    if current_user.role == Config.ROLE_CUSTOMER:
        query = query.filter_by(user_id=current_user.id)

    # Optional filters
    status = request.args.get("status")
    priority = request.args.get("priority")
    if status:
        query = query.filter_by(status=status)
    if priority:
        query = query.filter_by(priority=priority)

    tickets = query.order_by(Ticket.created_at.desc()).all()

    return jsonify({
        "count": len(tickets),
        "tickets": [t.to_dict() for t in tickets],
    }), 200


@ticket_bp.route("", methods=["POST"])
@token_required
def create_ticket(current_user):
    """
    Create a new ticket. Any authenticated user can create a ticket.

    Body (JSON):
        subject     : str  (required)
        description : str  (required)
        priority    : str  (optional) default "medium"
        category    : str  (optional)
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body must be JSON."}), 400

    if not data.get("subject") or not data.get("description"):
        return jsonify({"error": "'subject' and 'description' are required."}), 400

    ticket = Ticket(
        user_id=current_user.id,
        subject=data["subject"],
        description=data["description"],
        priority=data.get("priority", "medium"),
        category=data.get("category"),
    )
    db.session.add(ticket)
    db.session.commit()

    return jsonify({
        "message": f"Ticket #{ticket.id} created.",
        "ticket": ticket.to_dict(),
    }), 201


@ticket_bp.route("/<int:ticket_id>", methods=["GET"])
@token_required
def get_ticket(current_user, ticket_id):
    """
    Get a single ticket by ID.
    Customers can only view their own tickets.
    """
    ticket = Ticket.query.get(ticket_id)
    if not ticket:
        return jsonify({"error": f"Ticket #{ticket_id} not found."}), 404

    if current_user.role == Config.ROLE_CUSTOMER and ticket.user_id != current_user.id:
        return jsonify({"error": "You can only view your own tickets."}), 403

    return jsonify({"ticket": ticket.to_dict()}), 200


@ticket_bp.route("/<int:ticket_id>", methods=["PUT"])
@token_required
@role_required(Config.ROLE_AGENT, Config.ROLE_ADMIN)
def update_ticket(current_user, ticket_id):
    """
    Update ticket fields. Only agents and admins can do this.

    Body (JSON) — all optional:
        status   : str
        priority : str
        category : str
        ai_summary        : str
        ai_suggested_reply: str
    """
    ticket = Ticket.query.get(ticket_id)
    if not ticket:
        return jsonify({"error": f"Ticket #{ticket_id} not found."}), 404

    data = request.get_json() or {}

    updatable_fields = ["status", "priority", "category", "ai_summary", "ai_suggested_reply"]
    for field in updatable_fields:
        if field in data:
            setattr(ticket, field, data[field])

    db.session.commit()
    return jsonify({
        "message": f"Ticket #{ticket_id} updated.",
        "ticket": ticket.to_dict(),
    }), 200


@ticket_bp.route("/<int:ticket_id>", methods=["DELETE"])
@token_required
@role_required(Config.ROLE_ADMIN)
def delete_ticket(current_user, ticket_id):
    """Delete a ticket. Admin only."""
    ticket = Ticket.query.get(ticket_id)
    if not ticket:
        return jsonify({"error": f"Ticket #{ticket_id} not found."}), 404

    db.session.delete(ticket)
    db.session.commit()
    return jsonify({"message": f"Ticket #{ticket_id} deleted."}), 200
