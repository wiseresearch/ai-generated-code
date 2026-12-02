"""Décorateurs (accès admin)."""
from functools import wraps

from flask import abort
from flask_login import current_user


def admin_required(f):
    """Vue réservée aux comptes avec is_admin=True."""

    @wraps(f)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated:
            abort(403)
        if not getattr(current_user, "is_admin", False):
            abort(403)
        return f(*args, **kwargs)

    return wrapped
