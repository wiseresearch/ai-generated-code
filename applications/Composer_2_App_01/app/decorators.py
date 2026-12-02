"""Décorateurs d'accès (admin) — redirections claires ou JSON 403 pour l'API."""
from functools import wraps

from flask import flash, jsonify, redirect, request, url_for
from flask_login import current_user


def admin_required(f):
    @wraps(f)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for("auth.login", next=request.path))
        if not getattr(current_user, "is_admin", False):
            if request.blueprint == "api":
                return jsonify({"error": "Accès administrateur requis."}), 403
            flash("Cette section est réservée aux administrateurs.", "danger")
            return redirect(url_for("dashboard.index"))
        return f(*args, **kwargs)

    return wrapped
