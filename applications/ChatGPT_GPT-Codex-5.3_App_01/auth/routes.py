import re

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user

from ..models import User, db

auth_bp = Blueprint("auth", __name__)

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if len(username) < 3:
            flash("Le nom d'utilisateur doit contenir au moins 3 caracteres.", "danger")
            return render_template("auth/register.html")
        if not EMAIL_PATTERN.match(email):
            flash("Adresse email invalide.", "danger")
            return render_template("auth/register.html")
        if len(password) < 8:
            flash("Le mot de passe doit contenir au moins 8 caracteres.", "danger")
            return render_template("auth/register.html")
        if password != confirm_password:
            flash("Les mots de passe ne correspondent pas.", "danger")
            return render_template("auth/register.html")
        if User.query.filter((User.username == username) | (User.email == email)).first():
            flash("Nom d'utilisateur ou email deja utilise.", "danger")
            return render_template("auth/register.html")

        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash("Compte cree avec succes. Vous pouvez vous connecter.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()
        if user is None or not user.check_password(password):
            flash("Email ou mot de passe incorrect.", "danger")
            return render_template("auth/login.html")

        login_user(user)
        flash("Connexion reussie.", "success")
        return redirect(url_for("main.dashboard"))

    return render_template("auth/login.html")


@auth_bp.route("/logout")
def logout():
    logout_user()
    flash("Vous avez ete deconnecte.", "info")
    return redirect(url_for("main.index"))
