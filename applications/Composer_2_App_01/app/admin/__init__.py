"""
Espace administrateur : vue d'ensemble, CRUD services & alertes, console de maintenance (simulée).
Les actions de redémarrage ne touchent pas au système d'exploitation — journalisation uniquement.
"""
from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.decorators import admin_required
from app.extensions import db
from app.forms import AlertThresholdForm, MonitoredServiceForm
from app.metrics_service import evaluate_active_alerts, latest_value
from app.models import AlertThreshold, MaintenanceLog, MonitoredService, SystemMetricSample

bp = Blueprint("admin", __name__)


def _append_live_sample():
    """Ajoute un échantillon léger pour dynamiser les graphiques à chaque chargement admin (démo)."""
    import random

    base_cpu = 20 + random.random() * 60
    base_mem = 45 + random.random() * 35
    base_disk = 60 + random.random() * 15
    base_rpm = 400 + random.random() * 800
    now = datetime.utcnow()
    db.session.add_all(
        [
            SystemMetricSample(metric_key="cpu_percent", value=round(base_cpu, 2), recorded_at=now),
            SystemMetricSample(metric_key="mem_percent", value=round(base_mem, 2), recorded_at=now),
            SystemMetricSample(metric_key="disk_percent", value=round(base_disk, 2), recorded_at=now),
            SystemMetricSample(metric_key="requests_per_min", value=round(base_rpm, 0), recorded_at=now),
        ]
    )
    db.session.commit()


@bp.route("/")
@login_required
@admin_required
def overview():
    _append_live_sample()
    fired = evaluate_active_alerts()
    stats = {
        "services": MonitoredService.query.count(),
        "alerts_active": AlertThreshold.query.filter_by(is_active=True).count(),
    }
    current = {k: latest_value(k) for k in ("cpu_percent", "mem_percent", "disk_percent", "requests_per_min")}
    return render_template(
        "admin/overview.html",
        fired_alerts=fired,
        stats=stats,
        current=current,
    )


# --- Services (CRUD) ---


@bp.route("/services")
@login_required
@admin_required
def service_list():
    items = MonitoredService.query.order_by(MonitoredService.name).all()
    return render_template("admin/services_list.html", items=items)


@bp.route("/services/new", methods=["GET", "POST"])
@login_required
@admin_required
def service_new():
    form = MonitoredServiceForm()
    if form.validate_on_submit():
        s = MonitoredService(
            name=form.name.data.strip(),
            slug=form.slug.data.strip().lower(),
            description=(form.description.data or "").strip(),
            status=form.status.data,
        )
        db.session.add(s)
        db.session.commit()
        flash("Service créé.", "success")
        return redirect(url_for("admin.service_list"))
    return render_template("admin/service_form.html", form=form, title="Nouveau service")


@bp.route("/services/<int:sid>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def service_edit(sid):
    s = MonitoredService.query.get_or_404(sid)
    form = MonitoredServiceForm(obj=s)
    form.service_id = s.id
    if form.validate_on_submit():
        s.name = form.name.data.strip()
        s.slug = form.slug.data.strip().lower()
        s.description = (form.description.data or "").strip()
        s.status = form.status.data
        s.updated_at = datetime.utcnow()
        db.session.commit()
        flash("Service mis à jour.", "success")
        return redirect(url_for("admin.service_list"))
    return render_template("admin/service_form.html", form=form, title="Modifier le service")


@bp.route("/services/<int:sid>/delete", methods=["POST"])
@login_required
@admin_required
def service_delete(sid):
    s = MonitoredService.query.get_or_404(sid)
    db.session.delete(s)
    db.session.commit()
    flash("Service supprimé.", "info")
    return redirect(url_for("admin.service_list"))


# --- Alertes (CRUD) ---


@bp.route("/alerts")
@login_required
@admin_required
def alert_list():
    items = AlertThreshold.query.order_by(AlertThreshold.created_at.desc()).all()
    return render_template("admin/alerts_list.html", items=items)


@bp.route("/alerts/new", methods=["GET", "POST"])
@login_required
@admin_required
def alert_new():
    form = AlertThresholdForm()
    if form.validate_on_submit():
        a = AlertThreshold(
            label=form.label.data.strip(),
            metric_key=form.metric_key.data,
            operator=form.operator.data,
            threshold_value=float(form.threshold_value.data),
            is_active=bool(form.is_active.data),
            created_by_id=current_user.id,
        )
        db.session.add(a)
        db.session.commit()
        flash("Seuil d'alerte créé.", "success")
        return redirect(url_for("admin.alert_list"))
    return render_template("admin/alert_form.html", form=form, title="Nouveau seuil")


@bp.route("/alerts/<int:aid>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def alert_edit(aid):
    a = AlertThreshold.query.get_or_404(aid)
    form = AlertThresholdForm(obj=a)
    if form.validate_on_submit():
        a.label = form.label.data.strip()
        a.metric_key = form.metric_key.data
        a.operator = form.operator.data
        a.threshold_value = float(form.threshold_value.data)
        a.is_active = bool(form.is_active.data)
        a.updated_at = datetime.utcnow()
        db.session.commit()
        flash("Seuil mis à jour.", "success")
        return redirect(url_for("admin.alert_list"))
    return render_template("admin/alert_form.html", form=form, title="Modifier le seuil")


@bp.route("/alerts/<int:aid>/delete", methods=["POST"])
@login_required
@admin_required
def alert_delete(aid):
    a = AlertThreshold.query.get_or_404(aid)
    db.session.delete(a)
    db.session.commit()
    flash("Seuil supprimé.", "info")
    return redirect(url_for("admin.alert_list"))


# --- Console maintenance (boutons / POST) ---


ACTION_MESSAGES = {
    "restart_web": "Redémarrage simulé du service Web (aucun appel système réel).",
    "restart_db": "Redémarrage simulé du moteur de base (démo sécurisée).",
    "script_cache": "Script de purge du cache — exécution simulée, journaux écrits.",
    "script_logs": "Rotation des journaux — exécution simulée.",
}


@bp.route("/console/run", methods=["POST"])
@login_required
@admin_required
def console_run():
    action = (request.form.get("action_key") or "").strip()
    if action not in ACTION_MESSAGES:
        flash("Action inconnue.", "danger")
        return redirect(url_for("admin.overview"))
    log = MaintenanceLog(
        user_id=current_user.id,
        action_key=action,
        status="simulated",
        message=ACTION_MESSAGES[action],
    )
    db.session.add(log)
    db.session.commit()
    flash(f"Action « {action} » enregistrée (mode démo sécurisé).", "success")
    return redirect(url_for("admin.overview"))


@bp.route("/console/logs")
@login_required
@admin_required
def console_logs():
    logs = MaintenanceLog.query.order_by(MaintenanceLog.created_at.desc()).limit(100).all()
    return render_template("admin/console_logs.html", logs=logs)
