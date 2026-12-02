import random

from flask import Blueprint, jsonify, request, session

from .db import get_db
from .utils import login_required

api_bp = Blueprint("api", __name__)
ALLOWED_COMMANDS = {
    "maintenance": "Maintenance terminee avec succes.",
    "restart_web": "Service WEB redemarre.",
    "restart_db": "Service DB redemarre.",
    "clear_cache": "Cache applicatif purge.",
}


@api_bp.route("/metrics", methods=["GET"])
@login_required
def metrics():
    db = get_db()
    servers = db.execute(
        "SELECT id, name, cpu_usage, ram_usage, disk_usage, status FROM servers ORDER BY name"
    ).fetchall()
    timeline = db.execute(
        """
        SELECT active_users, total_requests, error_rate, avg_response_ms, collected_at
        FROM platform_stats
        ORDER BY id DESC
        LIMIT 12
        """
    ).fetchall()
    timeline = list(reversed(timeline))
    return jsonify(
        {
            "servers": [dict(row) for row in servers],
            "timeline": [dict(row) for row in timeline],
        }
    )


@api_bp.route("/commands", methods=["POST"])
@login_required
def execute_command():
    payload = request.get_json(silent=True) or {}
    command = (payload.get("command") or "").strip()
    target_server_id = payload.get("target_server_id")
    if command not in ALLOWED_COMMANDS:
        return jsonify({"ok": False, "error": "Commande non autorisee."}), 400

    db = get_db()
    if target_server_id:
        server = db.execute("SELECT id, name FROM servers WHERE id = ?", (target_server_id,)).fetchone()
        if not server:
            return jsonify({"ok": False, "error": "Serveur cible introuvable."}), 400

    # Simulation de commande locale securisee (aucune commande systeme externe executee).
    result_message = ALLOWED_COMMANDS[command]
    status = "success"
    if random.random() < 0.08:
        status = "warning"
        result_message = "Operation terminee avec avertissement: verifier les logs serveur."

    db.execute(
        """
        INSERT INTO command_logs (user_id, command, target_server_id, status, output, executed_at)
        VALUES (?, ?, ?, ?, ?, datetime('now'))
        """,
        (session["user_id"], command, target_server_id, status, result_message),
    )
    db.commit()
    return jsonify({"ok": True, "status": status, "message": result_message})
