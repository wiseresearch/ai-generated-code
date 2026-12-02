"""
Blueprint : administration des utilisateurs (CRUD + gestion des rôles réservée admin).
"""
from __future__ import annotations

import re
from typing import Any

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..audit_service import write_audit
from ..auth import admin_only, current_user, login_required, staff_only
from ..extensions import db
from ..models import User
from ..security import get_csrf_token, validate_csrf

bp = Blueprint("admin", __name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

ROLE_ADMIN = "administrateur"
ROLE_TECH = "technicien"
ROLE_EMP = "employe"

ALL_ROLES = (ROLE_ADMIN, ROLE_TECH, ROLE_EMP)
TECH_CREATABLE_ROLES = (ROLE_TECH, ROLE_EMP)


def _snapshot(u: User) -> dict[str, Any]:
    return {
        "email": u.email,
        "full_name": u.full_name,
        "role": u.role,
        "department": u.department,
        "job_title": u.job_title,
        "phone": u.phone,
    }


def _audit_diff(actor: User, target: User, before: dict[str, Any]) -> None:
    after = _snapshot(target)
    for key, new_val in after.items():
        old_val = before.get(key)
        if old_val != new_val:
            write_audit(
                actor=actor,
                target_user=target,
                action="profile_update",
                field_name=key,
                old_value=old_val,
                new_value=new_val,
            )


def _validate_user_form(
    *,
    email: str,
    full_name: str,
    password: str | None,
    is_create: bool,
) -> list[str]:
    errs: list[str] = []
    if not EMAIL_RE.match(email or ""):
        errs.append("Adresse e-mail invalide.")
    if not full_name or len(full_name.strip()) < 2:
        errs.append("Le nom complet doit contenir au moins 2 caractères.")
    if is_create and (not password or len(password) < 8):
        errs.append("Le mot de passe doit contenir au moins 8 caractères pour un nouveau compte.")
    if not is_create and password and len(password) < 8:
        errs.append("Le nouveau mot de passe doit contenir au moins 8 caractères.")
    return errs


def _actor_can_touch_target(actor: User, target: User) -> bool:
    """Un technicien ne peut pas modifier ni supprimer un administrateur."""
    if actor.is_admin():
        return True
    if actor.is_technicien() and target.role == ROLE_ADMIN:
        return False
    return actor.is_technicien()


@bp.route("/users")
@login_required
@staff_only
def user_list():
    users = User.query.order_by(User.full_name.asc()).all()
    return render_template("admin/users_list.html", users=users)


@bp.route("/users/new", methods=["GET", "POST"])
@login_required
@staff_only
def user_new():
    actor = current_user()
    assert actor is not None

    allowed_roles = ALL_ROLES if actor.is_admin() else TECH_CREATABLE_ROLES

    if request.method == "POST":
        if not validate_csrf(request.form.get("csrf_token")):
            flash("Jeton CSRF invalide.", "danger")
            return render_template(
                "admin/user_form.html",
                mode="create",
                user=None,
                allowed_roles=allowed_roles,
                csrf_token=get_csrf_token(),
            ), 400

        email = (request.form.get("email") or "").strip().lower()
        full_name = (request.form.get("full_name") or "").strip()
        role = (request.form.get("role") or ROLE_EMP).strip()
        department = (request.form.get("department") or "").strip() or None
        job_title = (request.form.get("job_title") or "").strip() or None
        phone = (request.form.get("phone") or "").strip() or None
        password = request.form.get("password") or ""

        errs = _validate_user_form(email=email, full_name=full_name, password=password, is_create=True)
        if errs:
            for e in errs:
                flash(e, "danger")
            return (
                render_template(
                    "admin/user_form.html",
                    mode="create",
                    user=None,
                    allowed_roles=allowed_roles,
                    csrf_token=get_csrf_token(),
                ),
                400,
            )

        if role not in allowed_roles:
            flash("Rôle non autorisé pour votre profil.", "danger")
            return (
                render_template(
                    "admin/user_form.html",
                    mode="create",
                    user=None,
                    allowed_roles=allowed_roles,
                    csrf_token=get_csrf_token(),
                ),
                403,
            )

        if User.query.filter_by(email=email).first():
            flash("Cet e-mail est déjà utilisé.", "warning")
            return render_template(
                "admin/user_form.html",
                mode="create",
                user=None,
                allowed_roles=allowed_roles,
                csrf_token=get_csrf_token(),
            ), 400

        u = User(
            email=email,
            full_name=full_name,
            role=role,
            department=department,
            job_title=job_title,
            phone=phone,
        )
        u.set_password(password)
        db.session.add(u)
        db.session.flush()
        write_audit(
            actor=actor,
            target_user=u,
            action="user_create",
            message=f"Création du compte {u.email} avec le rôle {u.role}.",
        )
        db.session.commit()
        flash("Utilisateur créé.", "success")
        return redirect(url_for("admin.user_list"))

    return render_template(
        "admin/user_form.html",
        mode="create",
        user=None,
        allowed_roles=allowed_roles,
        csrf_token=get_csrf_token(),
    )


@bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
@staff_only
def user_edit(user_id: int):
    actor = current_user()
    assert actor is not None
    u = db.session.get(User, user_id)
    if u is None:
        abort(404)
    if not _actor_can_touch_target(actor, u):
        flash("Vous ne pouvez pas modifier un compte administrateur.", "danger")
        return redirect(url_for("admin.user_list"))

    allowed_roles = ALL_ROLES if actor.is_admin() else TECH_CREATABLE_ROLES

    if request.method == "POST":
        if not validate_csrf(request.form.get("csrf_token")):
            flash("Jeton CSRF invalide.", "danger")
            return render_template(
                "admin/user_form.html",
                mode="edit",
                user=u,
                allowed_roles=allowed_roles,
                csrf_token=get_csrf_token(),
            ), 400

        before = _snapshot(u)

        email = (request.form.get("email") or "").strip().lower()
        full_name = (request.form.get("full_name") or "").strip()
        role = (request.form.get("role") or u.role).strip()
        department = (request.form.get("department") or "").strip() or None
        job_title = (request.form.get("job_title") or "").strip() or None
        phone = (request.form.get("phone") or "").strip() or None
        password = request.form.get("password") or ""

        errs = _validate_user_form(email=email, full_name=full_name, password=password or None, is_create=False)
        if errs:
            for e in errs:
                flash(e, "danger")
            return (
                render_template(
                    "admin/user_form.html",
                    mode="edit",
                    user=u,
                    allowed_roles=allowed_roles,
                    csrf_token=get_csrf_token(),
                ),
                400,
            )

        if actor.is_technicien():
            # Le technicien ne gère pas les droits : le rôle reste inchangé côté serveur.
            role = u.role
        else:
            if role not in ALL_ROLES:
                flash("Rôle invalide.", "danger")
                return (
                    render_template(
                        "admin/user_form.html",
                        mode="edit",
                        user=u,
                        allowed_roles=allowed_roles,
                        csrf_token=get_csrf_token(),
                    ),
                    400,
                )

        other = User.query.filter(User.email == email, User.id != u.id).first()
        if other:
            flash("Cet e-mail est déjà utilisé par un autre compte.", "warning")
            return render_template(
                "admin/user_form.html",
                mode="edit",
                user=u,
                allowed_roles=allowed_roles,
                csrf_token=get_csrf_token(),
            ), 400

        u.email = email
        u.full_name = full_name
        u.role = role
        u.department = department
        u.job_title = job_title
        u.phone = phone
        if password:
            u.set_password(password)
            write_audit(
                actor=actor,
                target_user=u,
                action="password_reset",
                message="Mot de passe réinitialisé par un administrateur ou un technicien.",
            )

        _audit_diff(actor, u, before)
        db.session.commit()
        flash("Profil mis à jour.", "success")
        return redirect(url_for("admin.user_list"))

    return render_template(
        "admin/user_form.html",
        mode="edit",
        user=u,
        allowed_roles=allowed_roles,
        csrf_token=get_csrf_token(),
    )


@bp.route("/users/<int:user_id>/delete", methods=["POST"])
@login_required
@staff_only
def user_delete(user_id: int):
    actor = current_user()
    assert actor is not None
    u = db.session.get(User, user_id)
    if u is None:
        abort(404)
    if u.id == actor.id:
        flash("Vous ne pouvez pas supprimer votre propre compte depuis cette interface.", "warning")
        return redirect(url_for("admin.user_list"))
    if not _actor_can_touch_target(actor, u):
        flash("Suppression interdite pour ce compte.", "danger")
        return redirect(url_for("admin.user_list"))

    if not validate_csrf(request.form.get("csrf_token")):
        flash("Jeton CSRF invalide.", "danger")
        return redirect(url_for("admin.user_list"))

    write_audit(
        actor=actor,
        target_user=u,
        action="user_delete",
        message=f"Suppression du compte {u.email} ({u.full_name}).",
    )
    db.session.delete(u)
    db.session.commit()
    flash("Utilisateur supprimé.", "info")
    return redirect(url_for("admin.user_list"))


# Route réservée à l'administrateur : promotion / rétrogradation explicite (redirige vers l'édition)
@bp.route("/roles")
@login_required
@admin_only
def roles_hub():
    flash("Utilisez la fiche utilisateur pour modifier les rôles.", "info")
    return redirect(url_for("admin.user_list"))
