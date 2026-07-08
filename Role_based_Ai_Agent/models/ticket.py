"""
models/ticket.py — Support ticket model.

Status flow:  open → in_progress → resolved → closed
Priority:     low | medium | high | urgent
"""

from database import db
from datetime import datetime


class Ticket(db.Model):
    __tablename__ = "tickets"

    id = db.Column(db.Integer, primary_key=True)

    # FK to the customer who created the ticket
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    subject = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)

    # Ticket metadata
    status = db.Column(db.String(30), nullable=False, default="open")
    priority = db.Column(db.String(20), nullable=False, default="medium")
    category = db.Column(db.String(50), nullable=True)  # e.g. billing, technical

    # AI-generated fields (populated by agents)
    ai_summary = db.Column(db.Text, nullable=True)
    ai_suggested_reply = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "subject": self.subject,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "category": self.category,
            "ai_summary": self.ai_summary,
            "ai_suggested_reply": self.ai_suggested_reply,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    def __repr__(self):
        return f"<Ticket #{self.id} [{self.status}] - {self.subject[:30]}>"
