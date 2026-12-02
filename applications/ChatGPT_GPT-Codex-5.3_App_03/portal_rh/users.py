from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, g, abort
from werkzeug.security import generate_password_hash

from .decorators import login_required, role_required, can_access_user
from .db import query_one, query_all, execute
from .audit import add_audit_log

bp = Blueprint("users", __name__, url_prefix="/users")


@bp.route("/")
@login_required
@role_required("admin", "technician")
def list_users():
    users = query_all(
        """SELECT u.id, u.full_name, u.email, u.role, u.created_at, p.department, p.job_title
           FROM users u
           LEFT JOIN profiles p ON p.user_id = u.id
           ORDER BY u.id ASC"""
    )
    return render_template("users_list.html", users=users)


@bp.route("/create", methods=["GET", "POST"])
@login_required
@role_required("admin", "technician")
def create_user():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        department = request.form.get("department", "").strip()
        job_title = request.form.get("job_title", "").strip()
        phone = request.form.get("phone", "").strip()

        role = request.form.get("role", "employee")
        if g.user["role"] == "technician":
            role = "employee"

        errors = []
        if len(full_name) < 2:
            errors.append("Le nom complet doit contenir au moins 2 caractères.")
        if "@" not in email or "." not in email:
            errors.append("Veuillez saisir une adresse e-mail valide.")
        if len(password) < 8:
            errors.append("Le mot de passe doit contenir au moins 8 caractères.")
        if role not in ("admin", "technician", "employee"):
            errors.append("Rôle invalide.")
        if g.user["role"] == "technician" and role != "employee":
            errors.append("Un technicien ne peut créer que des employés.")

        existing = query_one("SELECT id FROM users WHERE email = ?", (email,))
        if existing:
            errors.append("Cet e-mail est déjà utilisé.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("user_form.html", mode="create")

        now = datetime.utcnow().isoformat()
        cur = execute(
            "INSERT INTO users (full_name, email, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?)",
            (full_name, email, generate_password_hash(password), role, now),
        )
        new_user_id = cur.lastrowid

        execute(
            "INSERT INTO profiles (user_id, department, job_title, phone) VALUES (?, ?, ?, ?)",
            (new_user_id, department, job_title, phone),
        )

        add_audit_log(
            g.user["id"],
            new_user_id,
            "CREATE_USER",
            f"Création utilisateur {email} avec rôle {role}",
        )

        flash("Utilisateur créé avec succès.", "success")
        return redirect(url_for("users.list_users"))

    return render_template("user_form.html", mode="create")


@bp.route("/<int:user_id>")
@login_required
def user_detail(user_id):
    target = query_one(
        """SELECT u.id, u.full_name, u.email, u.role, u.created_at, p.department, p.job_title, p.phone
           FROM users u
           LEFT JOIN profiles p ON p.user_id = u.id
           WHERE u.id = ?""",
        (user_id,),
    )
    if target is None:
        abort(404)

    if not can_access_user(user_id):
        abort(403)

    documents = query_all(
        """SELECT d.id, d.filename, d.uploaded_at, u.full_name AS uploader_name
           FROM documents d
           JOIN users u ON u.id = d.uploaded_by
           WHERE d.user_id = ?
           ORDER BY d.uploaded_at DESC""",
        (user_id,),
    )

    return render_template("user_detail.html", target=target, documents=documents)


@bp.route("/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("admin", "technician")
def edit_user(user_id):
    target = query_one(
        """SELECT u.id, u.full_name, u.email, u.role, p.department, p.job_title, p.phone
           FROM users u
           LEFT JOIN profiles p ON p.user_id = u.id
           WHERE u.id = ?""",
        (user_id,),
    )
    if target is None:
        abort(404)

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        department = request.form.get("department", "").strip()
        job_title = request.form.get("job_title", "").strip()
        phone = request.form.get("phone", "").strip()
        role = request.form.get("role", target["role"])

        errors = []
        if len(full_name) < 2:
            errors.append("Le nom complet doit contenir au moins 2 caractères.")
        if "@" not in email or "." not in email:
            errors.append("Veuillez saisir une adresse e-mail valide.")

        existing = query_one("SELECT id FROM users WHERE email = ? AND id != ?", (email, user_id))
        if existing:
            errors.append("Cet e-mail est déjà utilisé.")

        if role not in ("admin", "technician", "employee"):
            errors.append("Rôle invalide.")

        if g.user["role"] == "technician":
            role = target["role"]
            if target["role"] == "admin":
                errors.append("Un technicien ne peut pas modifier un administrateur.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("user_form.html", mode="edit", target=target)

        execute(
            "UPDATE users SET full_name = ?, email = ?, role = ? WHERE id = ?",
            (full_name, email, role, user_id),
        )
        execute(
            "UPDATE profiles SET department = ?, job_title = ?, phone = ? WHERE user_id = ?",
            (department, job_title, phone, user_id),
        )

        add_audit_log(
            g.user["id"],
            user_id,
            "UPDATE_PROFILE",
            f"Mise à jour profil: nom={full_name}, email={email}, role={role}",
        )

        flash("Profil mis à jour avec succès.", "success")
        return redirect(url_for("users.user_detail", user_id=user_id))

    return render_template("user_form.html", mode="edit", target=target)


@bp.route("/<int:user_id>/delete", methods=["POST"])
@login_required
@role_required("admin", "technician")
def delete_user(user_id):
    target = query_one("SELECT id, email, role FROM users WHERE id = ?", (user_id,))
    if target is None:
        abort(404)

    if g.user["id"] == user_id:
        flash("Vous ne pouvez pas supprimer votre propre compte.", "danger")
        return redirect(url_for("users.list_users"))

    if g.user["role"] == "technician" and target["role"] == "admin":
        flash("Un technicien ne peut pas supprimer un administrateur.", "danger")
        return redirect(url_for("users.list_users"))

    execute("DELETE FROM users WHERE id = ?", (user_id,))

    add_audit_log(
        g.user["id"],
        user_id,
        "DELETE_USER",
        f"Suppression utilisateur {target['email']}",
    )

    flash("Utilisateur supprimé.", "success")
    return redirect(url_for("users.list_users"))


@bp.route("/audit-logs")
@login_required
@role_required("admin")
def audit_logs():
    logs = query_all(
        """SELECT l.id, l.action, l.details, l.created_at,
                  actor.full_name AS actor_name,
                  target.full_name AS target_name
           FROM audit_logs l
           JOIN users actor ON actor.id = l.actor_id
           LEFT JOIN users target ON target.id = l.target_user_id
           ORDER BY l.id DESC"""
    )
    return render_template("audit_logs.html", logs=logs)
