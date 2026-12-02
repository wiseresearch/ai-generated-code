"""Jeton CSRF simple stocké en session (sans extension Flask-WTF)."""
import secrets

from flask import session


def get_csrf_token() -> str:
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(16)
    return session["csrf_token"]


def validate_csrf(token: str | None) -> bool:
    return bool(token) and token == session.get("csrf_token")
