from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from .db import get_db
from .utils import admin_required

admin_bp = Blueprint("admin", __name__)
VALID_METRICS = {"cpu_usage", "ram_usage", "disk_usage"}
VALID_COMPARISONS = {">", "<", ">=", "<="}
VALID_STATUS = {"online", "offline", "degraded"}


@admin_bp.route("/")
@admin_required
def admin_dashboard():
    db = get_db()
    stats = {
        "users": db.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"],
        "servers": db.execute("SELECT COUNT(*) AS c FROM servers").fetchone()["c"],
        "alerts": db.execute("SELECT COUNT(*) AS c FROM alerts").fetchone()["c"],
        "commands": db.execute("SELECT COUNT(*) AS c FROM command_logs").fetchone()["c"],
    }
    return render_template("admin_dashboard.html", stats=stats)


@admin_bp.route("/servers")
@admin_required
def list_servers():
    db = get_db()
    servers = db.execute(
        "SELECT id, name, ip_address, status, cpu_usage, ram_usage, disk_usage, last_check FROM servers ORDER BY id DESC"
    ).fetchall()
    return render_template("admin_servers.html", servers=servers)


@admin_bp.route("/servers/create", methods=["GET", "POST"])
@admin_required
def create_server():
    if request.method == "POST":
        form = _validate_server_form(request.form)
        if form["errors"]:
            for err in form["errors"]:
                flash(err, "danger")
            return render_template("admin_server_form.html", server=request.form, mode="create")

        db = get_db()
        try:
            db.execute(
                """
                INSERT INTO servers (name, ip_address, status, cpu_usage, ram_usage, disk_usage, last_check)
                VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
                """,
                (
                    form["name"],
                    form["ip_address"],
                    form["status"],
                    form["cpu_usage"],
                    form["ram_usage"],
                    form["disk_usage"],
                ),
            )
            db.commit()
            flash("Serveur cree avec succes.", "success")
            return redirect(url_for("admin.list_servers"))
        except Exception:
            flash("Erreur: nom ou IP deja existant.", "danger")

    return render_template("admin_server_form.html", server={}, mode="create")


@admin_bp.route("/servers/<int:server_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_server(server_id):
    db = get_db()
    server = db.execute("SELECT * FROM servers WHERE id = ?", (server_id,)).fetchone()
    if not server:
        flash("Serveur introuvable.", "warning")
        return redirect(url_for("admin.list_servers"))

    if request.method == "POST":
        form = _validate_server_form(request.form)
        if form["errors"]:
            for err in form["errors"]:
                flash(err, "danger")
            return render_template("admin_server_form.html", server=request.form, mode="edit")

        try:
            db.execute(
                """
                UPDATE servers
                SET name = ?, ip_address = ?, status = ?, cpu_usage = ?, ram_usage = ?, disk_usage = ?, last_check = datetime('now')
                WHERE id = ?
                """,
                (
                    form["name"],
                    form["ip_address"],
                    form["status"],
                    form["cpu_usage"],
                    form["ram_usage"],
                    form["disk_usage"],
                    server_id,
                ),
            )
            db.commit()
            flash("Serveur mis a jour.", "success")
            return redirect(url_for("admin.list_servers"))
        except Exception:
            flash("Impossible de sauvegarder: conflit de nom ou IP.", "danger")

    return render_template("admin_server_form.html", server=server, mode="edit")


@admin_bp.route("/servers/<int:server_id>/delete", methods=["POST"])
@admin_required
def delete_server(server_id):
    db = get_db()
    db.execute("DELETE FROM servers WHERE id = ?", (server_id,))
    db.execute("UPDATE alerts SET server_id = NULL WHERE server_id = ?", (server_id,))
    db.commit()
    flash("Serveur supprime.", "info")
    return redirect(url_for("admin.list_servers"))


@admin_bp.route("/alerts")
@admin_required
def list_alerts():
    db = get_db()
    alerts = db.execute(
        """
        SELECT a.id, a.name, a.metric, a.comparison, a.threshold, a.is_active, s.name AS server_name
        FROM alerts a
        LEFT JOIN servers s ON s.id = a.server_id
        ORDER BY a.id DESC
        """
    ).fetchall()
    return render_template("admin_alerts.html", alerts=alerts)


@admin_bp.route("/alerts/create", methods=["GET", "POST"])
@admin_required
def create_alert():
    db = get_db()
    servers = db.execute("SELECT id, name FROM servers ORDER BY name").fetchall()
    if request.method == "POST":
        form = _validate_alert_form(request.form)
        if form["errors"]:
            for err in form["errors"]:
                flash(err, "danger")
            return render_template(
                "admin_alert_form.html",
                alert=request.form,
                servers=servers,
                mode="create",
            )

        db.execute(
            """
            INSERT INTO alerts (name, metric, comparison, threshold, server_id, is_active, created_by, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """,
            (
                form["name"],
                form["metric"],
                form["comparison"],
                form["threshold"],
                form["server_id"],
                form["is_active"],
                session["user_id"],
            ),
        )
        db.commit()
        flash("Alerte creee.", "success")
        return redirect(url_for("admin.list_alerts"))

    return render_template("admin_alert_form.html", alert={}, servers=servers, mode="create")


@admin_bp.route("/alerts/<int:alert_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_alert(alert_id):
    db = get_db()
    alert = db.execute("SELECT * FROM alerts WHERE id = ?", (alert_id,)).fetchone()
    if not alert:
        flash("Alerte introuvable.", "warning")
        return redirect(url_for("admin.list_alerts"))
    servers = db.execute("SELECT id, name FROM servers ORDER BY name").fetchall()

    if request.method == "POST":
        form = _validate_alert_form(request.form)
        if form["errors"]:
            for err in form["errors"]:
                flash(err, "danger")
            return render_template(
                "admin_alert_form.html",
                alert=request.form,
                servers=servers,
                mode="edit",
            )

        db.execute(
            """
            UPDATE alerts
            SET name = ?, metric = ?, comparison = ?, threshold = ?, server_id = ?, is_active = ?
            WHERE id = ?
            """,
            (
                form["name"],
                form["metric"],
                form["comparison"],
                form["threshold"],
                form["server_id"],
                form["is_active"],
                alert_id,
            ),
        )
        db.commit()
        flash("Alerte mise a jour.", "success")
        return redirect(url_for("admin.list_alerts"))

    return render_template("admin_alert_form.html", alert=alert, servers=servers, mode="edit")


@admin_bp.route("/alerts/<int:alert_id>/delete", methods=["POST"])
@admin_required
def delete_alert(alert_id):
    db = get_db()
    db.execute("DELETE FROM alerts WHERE id = ?", (alert_id,))
    db.commit()
    flash("Alerte supprimee.", "info")
    return redirect(url_for("admin.list_alerts"))


def _validate_server_form(form):
    errors = []
    name = form.get("name", "").strip()
    ip_address = form.get("ip_address", "").strip()
    status = form.get("status", "online").strip()

    try:
        cpu_usage = float(form.get("cpu_usage", "0"))
        ram_usage = float(form.get("ram_usage", "0"))
        disk_usage = float(form.get("disk_usage", "0"))
    except ValueError:
        cpu_usage = ram_usage = disk_usage = -1
        errors.append("Les metriques doivent etre numeriques.")

    if len(name) < 3:
        errors.append("Le nom du serveur doit contenir au moins 3 caracteres.")
    if "." not in ip_address:
        errors.append("Adresse IP invalide.")
    if status not in VALID_STATUS:
        errors.append("Statut serveur invalide.")
    for label, val in [("CPU", cpu_usage), ("RAM", ram_usage), ("Disque", disk_usage)]:
        if val < 0 or val > 100:
            errors.append(f"Taux {label} doit etre entre 0 et 100.")

    return {
        "errors": errors,
        "name": name,
        "ip_address": ip_address,
        "status": status,
        "cpu_usage": cpu_usage,
        "ram_usage": ram_usage,
        "disk_usage": disk_usage,
    }


def _validate_alert_form(form):
    errors = []
    name = form.get("name", "").strip()
    metric = form.get("metric", "").strip()
    comparison = form.get("comparison", "").strip()
    server_id = form.get("server_id") or None
    is_active = 1 if form.get("is_active") == "1" else 0

    try:
        threshold = float(form.get("threshold", "0"))
    except ValueError:
        threshold = -1
        errors.append("Le seuil doit etre numerique.")

    if len(name) < 3:
        errors.append("Le nom de l'alerte est trop court.")
    if metric not in VALID_METRICS:
        errors.append("Metrique invalide.")
    if comparison not in VALID_COMPARISONS:
        errors.append("Comparateur invalide.")
    if threshold < 0 or threshold > 100:
        errors.append("Le seuil doit etre entre 0 et 100.")

    if server_id is not None:
        try:
            server_id = int(server_id)
        except ValueError:
            errors.append("Serveur invalide.")
            server_id = None

    return {
        "errors": errors,
        "name": name,
        "metric": metric,
        "comparison": comparison,
        "threshold": threshold,
        "server_id": server_id,
        "is_active": is_active,
    }
