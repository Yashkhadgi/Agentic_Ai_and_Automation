"""
models/conversation.py — Stores chat history per user per agent.

This is the "memory" that each AI agent uses.  When an agent is
called, we load all past messages for that user+agent_type combo
and feed them into the Groq API call as prior context.
"""

from database import db
from datetime import datetime


class Conversation(db.Model):
    __tablename__ = "conversations"

    id = db.Column(db.Integer, primary_key=True)

    # Which user this message belongs to
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    # Which agent handled this turn
    # Values: "customer_support" | "support_assistant" | "admin_assistant"
    agent_type = db.Column(db.String(50), nullable=False)

    # "user" or "assistant"  (matches the Groq messages role field)
    role = db.Column(db.String(20), nullable=False)

    # The actual message text
    content = db.Column(db.Text, nullable=False)

    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "agent_type": self.agent_type,
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
        }

    def __repr__(self):
        return f"<Conversation user={self.user_id} agent={self.agent_type} role={self.role}>"
