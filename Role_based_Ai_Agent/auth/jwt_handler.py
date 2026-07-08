"""
auth/jwt_handler.py — Utility functions for creating and decoding JWT tokens.

We use plain PyJWT (not flask-jwt-extended) so it's easy to read and learn.
"""

import jwt
import datetime
from config import Config


def generate_token(user_id: int, role: str) -> str:
    """
    Create a signed JWT containing the user's id and role.
    Token expires after JWT_EXPIRY_HOURS (default 24h).
    """
    payload = {
        "user_id": user_id,
        "role": role,
        # iat = issued-at, exp = expiry
        "iat": datetime.datetime.utcnow(),
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=Config.JWT_EXPIRY_HOURS),
    }
    token = jwt.encode(payload, Config.JWT_SECRET_KEY, algorithm="HS256")
    return token


def decode_token(token: str) -> dict:
    """
    Decode and verify a JWT.

    Returns the payload dict on success.
    Raises jwt.ExpiredSignatureError or jwt.InvalidTokenError on failure.
    """
    payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=["HS256"])
    return payload
