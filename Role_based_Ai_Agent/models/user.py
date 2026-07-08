"""
models/user.py — User model.

Roles:
  - customer       : can open tickets and chat with Customer Support Agent
  - support_agent  : can view/update tickets and use Support Assistant Agent
  - admin          : full access + Admin Assistant Agent + analytics
"""

from database import db
from flask_bcrypt import generate_password_hash, check_password_hash
from datetime import datetime


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    # Role: "customer" | "support_agent" | "admin"
    role = db.Column(db.String(30), nullable=False, default="customer")

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    tickets = db.relationship("Ticket", backref="creator", lazy=True)
    conversations = db.relationship("Conversation", backref="user", lazy=True)

    # ── Password helpers ──────────────────────────────────────────────────────

    def set_password(self, raw_password: str):
        """Hash and store the password."""
        self.password_hash = generate_password_hash(raw_password).decode("utf-8")

    def check_password(self, raw_password: str) -> bool:
        """Return True if raw_password matches the stored hash."""
        return check_password_hash(self.password_hash, raw_password)

    # ── Serialization ─────────────────────────────────────────────────────────

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "created_at": self.created_at.isoformat(),
        }

    def __repr__(self):
        return f"<User {self.email} [{self.role}]>"
