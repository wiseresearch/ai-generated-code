"""Endpoints JSON pour graphiques et statistiques plateforme."""
from flask import Blueprint, jsonify, request

from flask_login import login_required

from app.decorators import admin_required
from app.metrics_service import evaluate_active_alerts, latest_value
from app.models import MonitoredService, SystemMetricSample, User

bp = Blueprint("api", __name__)


@bp.route("/metrics/series")
@login_required
@admin_required
def metrics_series():
    """Série temporelle pour Chart.js : ?metric=cpu_percent&limit=60"""
    metric = request.args.get("metric", "cpu_percent")
    limit = min(int(request.args.get("limit", 60)), 500)
    rows = (
        SystemMetricSample.query.filter_by(metric_key=metric)
        .order_by(SystemMetricSample.recorded_at.desc())
        .limit(limit)
        .all()
    )
    rows = list(reversed(rows))
    return jsonify(
        {
            "metric": metric,
            "labels": [r.recorded_at.strftime("%m-%d %H:%M") for r in rows],
            "values": [r.value for r in rows],
        }
    )


@bp.route("/metrics/current")
@login_required
@admin_required
def metrics_current():
    keys = ("cpu_percent", "mem_percent", "disk_percent", "requests_per_min")
    out = {}
    for k in keys:
        c = latest_value(k)
        out[k] = {"value": c.value if c else None, "at": c.recorded_at.isoformat() if c and c.recorded_at else None}
    out["alerts_fired"] = evaluate_active_alerts()
    return jsonify(out)


@bp.route("/stats/platform")
@login_required
@admin_required
def platform_stats():
    """Statistiques globales (agrégations simples pour le tableau de bord)."""
    user_count = User.query.count()
    service_count = MonitoredService.query.count()
    running = MonitoredService.query.filter_by(status="running").count()
    samples = SystemMetricSample.query.count()
    return jsonify(
        {
            "users_total": user_count,
            "services_total": service_count,
            "services_running": running,
            "metric_samples_total": samples,
        }
    )
