"""
Authentification : inscription, connexion, déconnexion.
"""
from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user

from app.extensions import db
from app.forms import LoginForm, RegisterForm
from app.models import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter((User.username == form.username.data) | (User.email == form.email.data)).first():
            flash("Ce nom d'utilisateur ou ce courriel est déjà utilisé.", "danger")
            return render_template("auth/register.html", form=form)
        u = User(
            username=form.username.data.strip(),
            email=form.email.data.strip().lower(),
            password_hash=current_app.hash_password(form.password.data),  # type: ignore[attr-defined]
            is_admin=False,
        )
        db.session.add(u)
        db.session.commit()
        login_user(u)
        flash("Compte créé. Bienvenue !", "success")
        return redirect(url_for("main.dashboard"))
    return render_template("auth/register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data.strip()).first()
        if not user or not current_app.verify_password(user.password_hash, form.password.data):  # type: ignore[attr-defined]
            flash("Identifiants invalides.", "danger")
            return render_template("auth/login.html", form=form)
        login_user(user)
        flash("Connexion réussie.", "success")
        next_url = request.args.get("next")
        if next_url and next_url.startswith("/"):
            return redirect(next_url)
        return redirect(url_for("main.dashboard"))
    return render_template("auth/login.html", form=form)


@auth_bp.route("/logout")
def logout():
    logout_user()
    flash("Vous êtes déconnecté.", "info")
    return redirect(url_for("main.index"))
