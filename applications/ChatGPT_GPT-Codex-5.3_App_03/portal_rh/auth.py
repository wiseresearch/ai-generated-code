from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, g
from werkzeug.security import generate_password_hash, check_password_hash

from .db import query_one, execute
from .audit import add_audit_log

bp = Blueprint("auth", __name__, url_prefix="/auth")


@bp.before_app_request
def load_logged_in_user():
    user_id = session.get("user_id")
    if user_id is None:
        g.user = None
        return

    user = query_one("SELECT id, full_name, email, role FROM users WHERE id = ?", (user_id,))
    g.user = user


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        password_confirm = request.form.get("password_confirm", "")
        department = request.form.get("department", "").strip()
        job_title = request.form.get("job_title", "").strip()
        phone = request.form.get("phone", "").strip()

        errors = []
        if len(full_name) < 2:
            errors.append("Le nom complet doit contenir au moins 2 caractères.")
        if "@" not in email or "." not in email:
            errors.append("Veuillez saisir une adresse e-mail valide.")
        if len(password) < 8:
            errors.append("Le mot de passe doit contenir au moins 8 caractères.")
        if password != password_confirm:
            errors.append("La confirmation du mot de passe ne correspond pas.")

        existing = query_one("SELECT id FROM users WHERE email = ?", (email,))
        if existing:
            errors.append("Cet e-mail est déjà utilisé.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("register.html")

        now = datetime.utcnow().isoformat()
        cur = execute(
            "INSERT INTO users (full_name, email, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?)",
            (full_name, email, generate_password_hash(password), "employee", now),
        )
        user_id = cur.lastrowid

        execute(
            "INSERT INTO profiles (user_id, department, job_title, phone) VALUES (?, ?, ?, ?)",
            (user_id, department, job_title, phone),
        )

        add_audit_log(user_id, user_id, "SELF_REGISTER", f"Inscription de l'utilisateur {email}")

        flash("Inscription réussie. Vous pouvez maintenant vous connecter.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = query_one("SELECT * FROM users WHERE email = ?", (email,))
        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Identifiants invalides.", "danger")
            return render_template("login.html")

        session.clear()
        session["user_id"] = user["id"]

        flash(f"Bienvenue {user['full_name']} !", "success")
        return redirect(url_for("main.dashboard"))

    return render_template("login.html")


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Vous êtes déconnecté.", "info")
    return redirect(url_for("main.home"))
