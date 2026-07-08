"""
database.py — SQLAlchemy instance + DB initializer.
Import `db` from here in every model and in the app factory.
"""

from flask_sqlalchemy import SQLAlchemy

# Single shared SQLAlchemy instance used across the whole project
db = SQLAlchemy()


def init_db(app):
    """Bind SQLAlchemy to the Flask app and create all tables."""
    db.init_app(app)
    with app.app_context():
        # Import models so SQLAlchemy sees them before create_all()
        from models import user, ticket, conversation  # noqa: F401
        db.create_all()
        print("✅ Database initialized successfully.")
