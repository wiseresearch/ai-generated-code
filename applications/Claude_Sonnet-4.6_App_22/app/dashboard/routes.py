from datetime import datetime, timedelta
from flask import render_template
from flask_login import login_required, current_user

from app.models import Server, Alert, AlertLog
from app.dashboard import dashboard_bp


@dashboard_bp.route('/')
@login_required
def index():
    servers = Server.query.order_by(Server.status, Server.name).all()
    active_alerts = Alert.query.filter_by(is_active=True).all()

    since = datetime.utcnow() - timedelta(hours=24)
    recent_logs = (AlertLog.query
                   .filter(AlertLog.triggered_at >= since)
                   .order_by(AlertLog.triggered_at.desc())
                   .limit(15).all())

    online_count  = Server.query.filter_by(status='online').count()
    warning_count = Server.query.filter_by(status='warning').count()
    offline_count = Server.query.filter_by(status='offline').count()

    server_metrics = {}
    for srv in servers:
        m = srv.get_latest_metric()
        if m:
            server_metrics[srv.id] = m

    # Pré-charger les objets Alert et Server pour les logs
    alert_map  = {a.id: a for a in active_alerts}
    server_map = {s.id: s for s in servers}

    return render_template(
        'dashboard/index.html',
        title='Tableau de Bord',
        servers=servers,
        active_alerts=active_alerts,
        recent_logs=recent_logs,
        online_count=online_count,
        warning_count=warning_count,
        offline_count=offline_count,
        server_metrics=server_metrics,
        alert_map=alert_map,
        server_map=server_map,
    )
