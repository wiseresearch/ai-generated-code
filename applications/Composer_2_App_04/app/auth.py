"""
Authentification par session et décorateurs de contrôle d'accès.
"""
from functools import wraps
from typing import Callable, TypeVar, cast

from flask import flash, redirect, request, session, url_for

from .extensions import db
from .models import User

F = TypeVar("F", bound=Callable[..., object])


def login_user(user: User) -> None:
    session.clear()
    session["user_id"] = user.id
    session.permanent = True


def logout_user() -> None:
    session.clear()


def current_user() -> User | None:
    uid = session.get("user_id")
    if not uid:
        return None
    return db.session.get(User, int(uid))


def login_required(view: F) -> F:
    @wraps(view)
    def wrapped(*args, **kwargs):
        if current_user() is None:
            flash("Vous devez être connecté pour accéder à cette page.", "warning")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)

    return cast(F, wrapped)


def roles_allowed(*roles: str) -> Callable[[F], F]:
    """Restreint l'accès aux rôles listés (noms internes : administrateur, technicien, employe)."""

    def decorator(view: F) -> F:
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = current_user()
            if user is None:
                flash("Connexion requise.", "warning")
                return redirect(url_for("auth.login", next=request.path))
            if user.role not in roles:
                flash("Vous n'avez pas les droits nécessaires pour cette action.", "danger")
                return redirect(url_for("main.dashboard"))
            return view(*args, **kwargs)

        return cast(F, wrapped)

    return decorator


def admin_only(view: F) -> F:
    return roles_allowed("administrateur")(view)


def staff_only(view: F) -> F:
    """Administrateur ou technicien."""
    return roles_allowed("administrateur", "technicien")(view)
