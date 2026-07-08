"""
routes/admin_routes.py — Admin-only analytics and management endpoints.

GET /api/admin/analytics          — Platform overview statistics
GET /api/admin/analytics/tickets  — Ticket breakdown stats
GET /api/admin/analytics/users    — User stats
GET /api/admin/analytics/agents   — AI agent usage stats
GET /api/admin/tickets/recent     — Most recent N tickets
GET /api/admin/users              — List all users
"""

from flask import Blueprint, request, jsonify

from auth.decorators import token_required, role_required
from services.analytics_service import (
    get_ticket_stats,
    get_user_stats,
    get_recent_tickets,
    get_conversation_stats,
)
from models.user import User
from config import Config

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.route("/analytics", methods=["GET"])
@token_required
@role_required(Config.ROLE_ADMIN)
def full_analytics(current_user):
    """
    Full platform analytics dashboard data.
    Returns all stats in one call.
    """
    return jsonify({
        "tickets": get_ticket_stats(),
        "users": get_user_stats(),
        "ai_agents": get_conversation_stats(),
        "recent_tickets": get_recent_tickets(limit=5),
    }), 200


@admin_bp.route("/analytics/tickets", methods=["GET"])
@token_required
@role_required(Config.ROLE_ADMIN)
def ticket_analytics(current_user):
    """Ticket statistics only."""
    return jsonify(get_ticket_stats()), 200


@admin_bp.route("/analytics/users", methods=["GET"])
@token_required
@role_required(Config.ROLE_ADMIN)
def user_analytics(current_user):
    """User statistics only."""
    return jsonify(get_user_stats()), 200


@admin_bp.route("/analytics/agents", methods=["GET"])
@token_required
@role_required(Config.ROLE_ADMIN)
def agent_analytics(current_user):
    """AI agent usage statistics only."""
    return jsonify(get_conversation_stats()), 200


@admin_bp.route("/tickets/recent", methods=["GET"])
@token_required
@role_required(Config.ROLE_ADMIN)
def recent_tickets(current_user):
    """
    Get the most recent tickets.
    Optional query param: ?limit=20 (default 10)
    """
    limit = request.args.get("limit", 10, type=int)
    limit = min(limit, 100)  # cap at 100
    return jsonify({
        "tickets": get_recent_tickets(limit=limit),
    }), 200


@admin_bp.route("/users", methods=["GET"])
@token_required
@role_required(Config.ROLE_ADMIN)
def list_users(current_user):
    """
    List all registered users.
    Optional query param: ?role=customer
    """
    role_filter = request.args.get("role")
    query = User.query
    if role_filter:
        query = query.filter_by(role=role_filter)

    users = query.order_by(User.created_at.desc()).all()
    return jsonify({
        "count": len(users),
        "users": [u.to_dict() for u in users],
    }), 200
