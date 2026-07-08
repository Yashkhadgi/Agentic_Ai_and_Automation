"""
routes/auth_routes.py — Authentication endpoints.

POST /api/auth/register  — Register a new user (default role: customer)
POST /api/auth/login     — Login and receive a JWT
GET  /api/auth/me        — Get current user profile (requires token)
"""

from flask import Blueprint, request, jsonify
from flask_bcrypt import Bcrypt

from database import db
from models.user import User
from auth.jwt_handler import generate_token
from auth.decorators import token_required
from config import Config

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")
bcrypt = Bcrypt()


@auth_bp.route("/register", methods=["POST"])
def register():
    """
    Register a new user.

    Body (JSON):
        name     : str  (required)
        email    : str  (required)
        password : str  (required)
        role     : str  (optional) — "customer" | "support_agent" | "admin"
                   Defaults to "customer". In a real app you'd restrict this.
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body must be JSON."}), 400

    # Validate required fields
    required = ["name", "email", "password"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"'{field}' is required."}), 400

    # Check for duplicate email
    if User.query.filter_by(email=data["email"]).first():
        return jsonify({"error": "An account with this email already exists."}), 409

    # Validate role
    valid_roles = {Config.ROLE_CUSTOMER, Config.ROLE_AGENT, Config.ROLE_ADMIN}
    role = data.get("role", Config.ROLE_CUSTOMER)
    if role not in valid_roles:
        return jsonify({"error": f"Invalid role. Must be one of: {list(valid_roles)}"}), 400

    # Create user
    user = User(name=data["name"], email=data["email"], role=role)
    user.set_password(data["password"])
    db.session.add(user)
    db.session.commit()

    # Issue token immediately so the user is logged in after registration
    token = generate_token(user.id, user.role)

    return jsonify({
        "message": "Account created successfully.",
        "token": token,
        "user": user.to_dict(),
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    """
    Login with email + password. Returns a JWT on success.

    Body (JSON):
        email    : str
        password : str
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body must be JSON."}), 400

    email = data.get("email", "").strip()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password."}), 401

    token = generate_token(user.id, user.role)

    return jsonify({
        "message": f"Welcome back, {user.name}!",
        "token": token,
        "user": user.to_dict(),
    }), 200


@auth_bp.route("/me", methods=["GET"])
@token_required
def get_profile(current_user):
    """
    Return the current user's profile.
    Requires: Authorization: Bearer <token>
    """
    return jsonify({"user": current_user.to_dict()}), 200
