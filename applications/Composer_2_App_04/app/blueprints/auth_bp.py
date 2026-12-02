"""Blueprint : inscription, connexion, déconnexion."""
import re

from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..audit_service import write_audit
from ..auth import current_user, login_user, logout_user
from ..extensions import db
from ..models import User
from ..security import get_csrf_token, validate_csrf

bp = Blueprint("auth", __name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _validate_register(email: str, password: str, full_name: str) -> list[str]:
    errors: list[str] = []
    if not full_name or len(full_name.strip()) < 2:
        errors.append("Le nom complet doit contenir au moins 2 caractères.")
    if not EMAIL_RE.match(email or ""):
        errors.append("Adresse e-mail invalide.")
    if len(password or "") < 8:
        errors.append("Le mot de passe doit contenir au moins 8 caractères.")
    return errors


def _validate_login(email: str, password: str) -> list[str]:
    errors: list[str] = []
    if not email:
        errors.append("L'e-mail est obligatoire.")
    if not password:
        errors.append("Le mot de passe est obligatoire.")
    return errors


@bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user():
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        if not validate_csrf(request.form.get("csrf_token")):
            flash("Session expirée ou jeton de sécurité invalide. Réessayez.", "danger")
            return render_template("auth/register.html", csrf_token=get_csrf_token()), 400

        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        full_name = (request.form.get("full_name") or "").strip()
        department = (request.form.get("department") or "").strip() or None
        job_title = (request.form.get("job_title") or "").strip() or None
        phone = (request.form.get("phone") or "").strip() or None

        errs = _validate_register(email, password, full_name)
        if errs:
            for e in errs:
                flash(e, "danger")
            return render_template("auth/register.html", csrf_token=get_csrf_token()), 400

        if User.query.filter_by(email=email).first():
            flash("Un compte existe déjà avec cette adresse e-mail.", "warning")
            return render_template("auth/register.html", csrf_token=get_csrf_token()), 400

        user = User(
            email=email,
            full_name=full_name,
            role="employe",  # l'inscription publique crée toujours un employé
            department=department,
            job_title=job_title,
            phone=phone,
        )
        user.set_password(password)
        db.session.add(user)
        db.session.flush()
        write_audit(
            actor=user,
            target_user=user,
            action="self_register",
            message="Création de compte par auto-inscription (rôle employé).",
        )
        db.session.commit()
        login_user(user)
        flash("Bienvenue ! Votre compte employé a été créé.", "success")
        return redirect(url_for("main.dashboard"))

    return render_template("auth/register.html", csrf_token=get_csrf_token())


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user():
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        if not validate_csrf(request.form.get("csrf_token")):
            flash("Session expirée ou jeton de sécurité invalide.", "danger")
            return render_template("auth/login.html", csrf_token=get_csrf_token()), 400

        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        errs = _validate_login(email, password)
        if errs:
            for e in errs:
                flash(e, "danger")
            return render_template("auth/login.html", csrf_token=get_csrf_token()), 400

        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            flash("Identifiants incorrects.", "danger")
            return render_template("auth/login.html", csrf_token=get_csrf_token()), 401

        login_user(user)
        flash(f"Bonjour {user.full_name}.", "success")
        nxt = request.args.get("next") or url_for("main.dashboard")
        if not nxt.startswith("/"):
            nxt = url_for("main.dashboard")
        return redirect(nxt)

    return render_template("auth/login.html", csrf_token=get_csrf_token())


@bp.route("/logout", methods=["POST"])
def logout():
    if not validate_csrf(request.form.get("csrf_token")):
        flash("Jeton CSRF invalide.", "danger")
        return redirect(url_for("main.index"))
    logout_user()
    flash("Vous avez été déconnecté.", "info")
    return redirect(url_for("main.index"))
