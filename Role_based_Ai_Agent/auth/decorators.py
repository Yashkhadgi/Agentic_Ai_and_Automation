"""
auth/decorators.py — Route protection decorators.

Usage:
    @token_required                    # any authenticated user
    @role_required("admin")            # only admins
    @role_required("support_agent", "admin")  # agents or admins

The decorated function receives `current_user` as its first argument
(after self in class-based views).
"""

from functools import wraps
from flask import request, jsonify
import jwt

from auth.jwt_handler import decode_token
from models.user import User


def token_required(f):
    """Verify that a valid JWT is present in the Authorization header."""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing or malformed Authorization header. Use: Bearer <token>"}), 401

        token = auth_header.split(" ")[1]

        try:
            payload = decode_token(token)
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token has expired. Please log in again."}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token."}), 401

        # Fetch the user from DB so routes always get the freshest data
        current_user = User.query.get(payload["user_id"])
        if not current_user:
            return jsonify({"error": "User not found."}), 401

        return f(current_user, *args, **kwargs)

    return decorated


def role_required(*allowed_roles):
    """
    Restrict a route to specific roles.
    Must be used AFTER @token_required.

    Example:
        @token_required
        @role_required("admin")
        def my_view(current_user): ...
    """
    def decorator(f):
        @wraps(f)
        def decorated(current_user, *args, **kwargs):
            if current_user.role not in allowed_roles:
                return jsonify({
                    "error": f"Access denied. Required role(s): {list(allowed_roles)}. "
                             f"Your role: {current_user.role}"
                }), 403
            return f(current_user, *args, **kwargs)
        return decorated
    return decorator
