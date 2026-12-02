from flask import Blueprint, render_template, session

from .db import get_db
from .utils import login_required

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return render_template("index.html")


@main_bp.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    servers = db.execute(
        "SELECT id, name, ip_address, status, cpu_usage, ram_usage, disk_usage FROM servers ORDER BY name"
    ).fetchall()
    alerts = db.execute(
        """
        SELECT a.id, a.name, a.metric, a.comparison, a.threshold, s.name AS server_name
        FROM alerts a
        LEFT JOIN servers s ON s.id = a.server_id
        WHERE a.is_active = 1
        ORDER BY a.id DESC
        """
    ).fetchall()
    logs = db.execute(
        """
        SELECT cl.command, cl.status, cl.output, cl.executed_at, s.name AS server_name
        FROM command_logs cl
        LEFT JOIN servers s ON s.id = cl.target_server_id
        WHERE cl.user_id = ?
        ORDER BY cl.id DESC
        LIMIT 8
        """,
        (session["user_id"],),
    ).fetchall()

    return render_template("dashboard.html", servers=servers, alerts=alerts, logs=logs)
