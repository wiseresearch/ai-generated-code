"""Blueprint authentification : inscription, connexion, déconnexion."""
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db
from app.models import User

bp = Blueprint("auth", __name__, url_prefix="/auth")


def _validate_register(email, password, password2, full_name):
    errors = []
    if not full_name or len(full_name.strip()) < 2:
        errors.append("Le nom complet est trop court.")
    if not email or "@" not in email:
        errors.append("Adresse e-mail invalide.")
    if not password or len(password) < 6:
        errors.append("Le mot de passe doit contenir au moins 6 caractères.")
    if password != password2:
        errors.append("Les mots de passe ne correspondent pas.")
    return errors


@bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("shop.dashboard"))
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        full_name = (request.form.get("full_name") or "").strip()
        password = request.form.get("password") or ""
        password2 = request.form.get("password2") or ""

        errs = _validate_register(email, password, password2, full_name)
        if errs:
            for e in errs:
                flash(e, "danger")
            return render_template(
                "auth/register.html",
                email=email,
                full_name=full_name,
            )

        if User.query.filter_by(email=email).first():
            flash("Cette adresse e-mail est déjà utilisée.", "danger")
            return render_template("auth/register.html", email=email, full_name=full_name)

        user = User(email=email, full_name=full_name, is_admin=False)
        user.password_hash = generate_password_hash(password)
        db.session.add(user)
        db.session.commit()
        flash("Compte créé. Vous pouvez vous connecter.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("shop.dashboard"))
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        remember = bool(request.form.get("remember"))

        user = User.query.filter_by(email=email).first()
        if not user or not check_password_hash(user.password_hash, password):
            flash("E-mail ou mot de passe incorrect.", "danger")
            return render_template("auth/login.html", email=email)

        login_user(user, remember=remember)
        flash("Connexion réussie.", "success")
        next_url = request.args.get("next")
        if next_url and next_url.startswith("/"):
            return redirect(next_url)
        return redirect(url_for("shop.dashboard"))

    return render_template("auth/login.html")


@bp.route("/logout")
def logout():
    logout_user()
    flash("Vous êtes déconnecté.", "info")
    return redirect(url_for("shop.index"))
