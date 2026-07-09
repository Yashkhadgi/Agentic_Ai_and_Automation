"""
main.py — Flask application factory.

Creates and configures the Flask app, registers all blueprints,
and initializes the database. Import create_app() from here.
"""

from flask import Flask, jsonify, render_template
from flask_bcrypt import Bcrypt

from config import Config
from database import init_db

bcrypt = Bcrypt()


def create_app() -> Flask:
    """
    Application factory pattern.

    Returns a fully configured Flask app instance.
    Usage:
        app = create_app()
        app.run()
    """
    app = Flask(__name__)
    app.config.from_object(Config)

    # ── Initialize extensions ─────────────────────────────────────────────────
    bcrypt.init_app(app)

    # ── Initialize database ───────────────────────────────────────────────────
    init_db(app)

    # ── Register blueprints ───────────────────────────────────────────────────
    from routes.auth_routes import auth_bp
    from routes.ticket_routes import ticket_bp
    from routes.chat_routes import chat_bp
    from routes.admin_routes import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(ticket_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(admin_bp)

    # ── Full-Stack Web App UI ─────────────────────────────────────────────────
    @app.route("/")
    def index():
        return render_template("index.html")

    # ── Health check endpoint ─────────────────────────────────────────────────
    @app.route("/api/health")
    def health():
        return jsonify({
            "service": "AI Customer Support Platform",
            "version": "1.0.0",
            "status": "running",
            "endpoints": {
                "auth": [
                    "POST /api/auth/register",
                    "POST /api/auth/login",
                    "GET  /api/auth/me",
                ],
                "tickets": [
                    "GET    /api/tickets",
                    "POST   /api/tickets",
                    "GET    /api/tickets/<id>",
                    "PUT    /api/tickets/<id>",
                    "DELETE /api/tickets/<id>",
                ],
                "ai_chat": [
                    "POST   /api/chat",
                    "POST   /api/chat/summarize/<ticket_id>",
                    "POST   /api/chat/reply/<ticket_id>",
                    "GET    /api/chat/history",
                    "DELETE /api/chat/history",
                ],
                "admin": [
                    "GET /api/admin/analytics",
                    "GET /api/admin/analytics/tickets",
                    "GET /api/admin/analytics/users",
                    "GET /api/admin/analytics/agents",
                    "GET /api/admin/tickets/recent",
                    "GET /api/admin/users",
                ],
            },
        }), 200

    # ── Global error handlers ─────────────────────────────────────────────────
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Endpoint not found."}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"error": "Method not allowed."}), 405

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({"error": "Internal server error.", "detail": str(e)}), 500

    return app
