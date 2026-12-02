"""Tableau de bord utilisateur authentifié (non-admin)."""
from flask import Blueprint, render_template
from flask_login import current_user, login_required

from app.models import MaintenanceLog, SystemMetricSample

bp = Blueprint("dashboard", __name__)


@bp.route("/")
@login_required
def index():
    if current_user.is_admin:
        from flask import redirect, url_for

        return redirect(url_for("admin.overview"))

    # Dernières métriques agrégées pour aperçu personnel
    latest = {}
    for key in ("cpu_percent", "mem_percent"):
        row = (
            SystemMetricSample.query.filter_by(metric_key=key)
            .order_by(SystemMetricSample.recorded_at.desc())
            .first()
        )
        latest[key] = row.value if row else None

    recent_logs = (
        MaintenanceLog.query.filter_by(user_id=current_user.id)
        .order_by(MaintenanceLog.created_at.desc())
        .limit(5)
        .all()
    )
    return render_template("dashboard/index.html", latest=latest, recent_logs=recent_logs)
