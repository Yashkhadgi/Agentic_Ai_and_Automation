"""
config.py — Central configuration for the Flask app.
Loads environment variables and sets app-wide settings.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Flask
    SECRET_KEY = os.getenv("JWT_SECRET_KEY", "fallback-secret-key")

    # SQLite database stored in the instance folder
    SQLALCHEMY_DATABASE_URI = "sqlite:///support_platform.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Groq
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MODEL = "llama-3.1-8b-instant"

    # JWT
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "fallback-secret-key")
    JWT_EXPIRY_HOURS = 24

    # User roles (string constants — used everywhere for consistency)
    ROLE_CUSTOMER = "customer"
    ROLE_AGENT = "support_agent"
    ROLE_ADMIN = "admin"
