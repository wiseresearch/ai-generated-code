"""
API JSON — métriques temps réel, alertes actives, exécution de commandes.
"""
import random
import math
import time
from datetime import datetime, timedelta

from flask import jsonify, request
from flask_login import login_required, current_user

from app.extensions import db
from app.models import Server, ServerMetric, Alert, AlertLog, Command, CommandLog, User
from app.api import api_bp


# ── Helpers ────────────────────────────────────────────────────────────────

def _sim_value(base: float, variance: float, seed_offset: float = 0.0) -> float:
    """Génère une valeur réaliste avec variation sinusoïdale + bruit gaussien."""
    t = time.time() + seed_offset
    return round(max(2.0, min(99.9,
        base
        + math.sin(t * 0.004) * variance * 0.4
        + random.gauss(0, variance * 0.15)
    )), 1)


def _check_alerts(server: Server, metric: ServerMetric) -> None:
    """Enregistre un AlertLog si un seuil est franchi (évite les doublons < 5 min)."""
    active = Alert.query.filter_by(is_active=True).filter(
        (Alert.server_id == server.id) | (Alert.server_id == None)
    ).all()
    value_map = {
        'cpu': metric.cpu_usage, 'memory': metric.memory_usage,
        'disk': metric.disk_usage, 'network_in': metric.network_in,
        'network_out': metric.network_out,
    }
    for al in active:
        val = value_map.get(al.metric_type)
        if val is None:
            continue
        triggered = (
            (al.operator == '>'  and val >  al.threshold) or
            (al.operator == '>=' and val >= al.threshold) or
            (al.operator == '<'  and val <  al.threshold) or
            (al.operator == '<=' and val <= al.threshold)
        )
        if triggered:
            cutoff = datetime.utcnow() - timedelta(minutes=5)
            recent = AlertLog.query.filter_by(
                alert_id=al.id, server_id=server.id, resolved_at=None
            ).filter(AlertLog.triggered_at >= cutoff).first()
            if not recent:
                db.session.add(AlertLog(alert_id=al.id, server_id=server.id, triggered_value=val))
    db.session.commit()


# ── Endpoints ──────────────────────────────────────────────────────────────

@api_bp.route('/metrics/overview')
@login_required
def metrics_overview():
    servers = Server.query.all()
    now     = datetime.utcnow()
    result  = []

    for srv in servers:
        if srv.status == 'offline':
            result.append({'server_id': srv.id, 'server_name': srv.name,
                           'ip': srv.ip_address, 'status': srv.status,
                           'environment': srv.environment,
                           'cpu': 0, 'memory': 0, 'disk': 0,
                           'network_in': 0, 'network_out': 0,
                           'timestamp': now.isoformat()})
            continue

        latest = srv.get_latest_metric()
        stale  = (not latest) or ((now - latest.timestamp).total_seconds() > 30)

        if stale:
            base_cpu  = 30 + (srv.id * 7)  % 55
            base_mem  = 45 + (srv.id * 11) % 40
            base_disk = 35 + (srv.id * 13) % 50
            if srv.status == 'warning':
                base_cpu = min(92, base_cpu * 1.45)
            m = ServerMetric(
                server_id    = srv.id,
                cpu_usage    = _sim_value(base_cpu,  12, srv.id * 100),
                memory_usage = _sim_value(base_mem,   8, srv.id * 200),
                disk_usage   = _sim_value(base_disk,  3, srv.id * 300),
                network_in   = round(random.uniform(2, 130), 2),
                network_out  = round(random.uniform(1,  65), 2),
                timestamp    = now,
            )
            db.session.add(m)
            db.session.commit()
            latest = m

        _check_alerts(srv, latest)

        result.append({
            'server_id':   srv.id,
            'server_name': srv.name,
            'ip':          srv.ip_address,
            'status':      srv.status,
            'environment': srv.environment,
            'cpu':         round(latest.cpu_usage,    1),
            'memory':      round(latest.memory_usage, 1),
            'disk':        round(latest.disk_usage,   1),
            'network_in':  round(latest.network_in,   2),
            'network_out': round(latest.network_out,  2),
            'timestamp':   latest.timestamp.isoformat(),
        })

    return jsonify(result)


@api_bp.route('/metrics/history/<int:server_id>')
@login_required
def metrics_history(server_id):
    srv   = Server.query.get_or_404(server_id)
    hours = min(int(request.args.get('hours', 6)), 24)
    since = datetime.utcnow() - timedelta(hours=hours)

    metrics = (srv.metrics
               .filter(ServerMetric.timestamp >= since)
               .order_by(ServerMetric.timestamp.asc())
               .all())

    return jsonify([{
        'timestamp':   m.timestamp.strftime('%H:%M'),
        'cpu':         round(m.cpu_usage,    1),
        'memory':      round(m.memory_usage, 1),
        'disk':        round(m.disk_usage,   1),
        'network_in':  round(m.network_in,   2),
        'network_out': round(m.network_out,  2),
    } for m in metrics])


@api_bp.route('/alerts/active')
@login_required
def active_alerts():
    since = datetime.utcnow() - timedelta(hours=3)
    rows  = (db.session.query(AlertLog, Alert, Server)
             .join(Alert,  AlertLog.alert_id  == Alert.id)
             .join(Server, AlertLog.server_id == Server.id)
             .filter(AlertLog.triggered_at >= since)
             .order_by(AlertLog.triggered_at.desc())
             .limit(25).all())

    return jsonify([{
        'id':           log.id,
        'alert_name':   alert.name,
        'server_name':  server.name,
        'metric':       alert.metric_type,
        'threshold':    alert.threshold,
        'value':        log.triggered_value,
        'severity':     alert.severity,
        'triggered_at': log.triggered_at.strftime('%d/%m %H:%M'),
    } for log, alert, server in rows])


@api_bp.route('/stats/global')
@login_required
def global_stats():
    return jsonify({
        'total_servers':   Server.query.count(),
        'online_servers':  Server.query.filter_by(status='online').count(),
        'warning_servers': Server.query.filter_by(status='warning').count(),
        'offline_servers': Server.query.filter_by(status='offline').count(),
        'total_users':     User.query.count(),
        'total_alerts':    Alert.query.filter_by(is_active=True).count(),
        'timestamp':       datetime.utcnow().isoformat(),
    })


@api_bp.route('/commands/execute', methods=['POST'])
@login_required
def execute_command():
    if not current_user.is_admin:
        return jsonify({'error': 'Permission refusée'}), 403

    data       = request.get_json(silent=True) or {}
    command_id = data.get('command_id')
    server_id  = data.get('server_id')

    if not command_id:
        return jsonify({'error': 'command_id manquant'}), 400

    cmd = Command.query.get_or_404(command_id)
    if not cmd.is_active:
        return jsonify({'error': 'Commande désactivée'}), 400

    output = _simulate_output(cmd, server_id)

    log = CommandLog(
        command_id=cmd.id, user_id=current_user.id,
        server_id=int(server_id) if server_id else None,
        status='success', output=output, executed_at=datetime.utcnow(),
    )
    db.session.add(log)
    db.session.commit()

    return jsonify({
        'success':      True,
        'output':       output,
        'executed_at':  log.executed_at.strftime('%d/%m/%Y %H:%M:%S'),
        'command_name': cmd.name,
    })


# ── Simulation des sorties de commandes ────────────────────────────────────

def _simulate_output(cmd: Command, server_id) -> str:
    srv  = Server.query.get(server_id) if server_id else None
    host = srv.name if srv else 'localhost'
    now  = datetime.now()
    ri   = random.randint

    templates = {
        'diagnostic': f"""[{host}] $ {cmd.script}

top - {now.strftime('%H:%M:%S')} up {ri(10,365)} days, {ri(0,23)}:{ri(0,59):02d},  {ri(1,5)} users
Tasks: {ri(150,260)} total,   1 running, {ri(149,259)} sleeping
%Cpu(s): {random.uniform(5,55):.1f} us,  {random.uniform(1,12):.1f} sy,  0.0 ni, {random.uniform(30,80):.1f} id

Filesystem      Size  Used Avail Use% Mounted on
/dev/sda1        50G  {ri(15,40)}G  {ri(5,20)}G  {ri(30,85)}% /
/dev/sdb1       200G  {ri(50,150)}G {ri(30,100)}G  {ri(25,75)}% /data

              total        used        free
Mem:     {ri(8000,32000):8d}    {ri(2000,14000):8d}    {ri(1000,8000):8d}
Swap:    {ri(2000,8000):7d}      {ri(0,500):7d}    {ri(1000,7000):7d}

✓ Diagnostic terminé avec succès.""",

        'service': f"""[{host}] $ {cmd.script}

Arrêt du service en cours...
  Stopping service — Main process exited, code=exited, status=0/SUCCESS
  Deactivated successfully.
Démarrage du service...
  Started service.
  Active: active (running) since {now.strftime('%Y-%m-%d %H:%M:%S')}; 1s ago
  Main PID: {ri(10000,99999)}

✓ Service redémarré avec succès.""",

        'maintenance': f"""[{host}] $ {cmd.script}

Nettoyage /tmp        : {ri(50,500)} fichiers — {ri(10,200)} MB libérés
Nettoyage /var/tmp    : {ri(5,50)} fichiers — {ri(1,50)} MB libérés
Rotation logs         : {ri(3,8)} fichiers archivés
Cache vidé            : PONG (Redis répond)

Espace disque libéré  : {ri(50,500)} MB au total

✓ Maintenance terminée avec succès.""",

        'backup': f"""[{host}] $ {cmd.script}

Connexion PostgreSQL  : OK
Tables exportées      : {ri(20,120)}
Lignes traitées       : {ri(10000,1000000):,}
Compression gzip      : {ri(60,85)}%
Fichier créé          : /backup/db_{now.strftime('%Y%m%d_%H%M%S')}.sql.gz ({ri(50,600)} MB)

✓ Sauvegarde terminée avec succès.""",

        'security': f"""[{host}] $ {cmd.script}

Ports en écoute :
  TCP 0.0.0.0:22    → sshd
  TCP 0.0.0.0:80    → nginx
  TCP 0.0.0.0:443   → nginx
  TCP 127.0.0.1:5432 → postgresql
  TCP 127.0.0.1:6379 → redis

Connexions actives  : {ri(10,200)} ESTABLISHED

Certificats SSL     : expiration dans {ri(30,365)} jours

✓ Analyse de sécurité terminée.""",

        'monitoring': f"""[{host}] $ {cmd.script}

prometheus     : ● active (running) — uptime {ri(1,30)}d
node-exporter  : ● active (running)
alertmanager   : ● active (running)

Métriques collectées : {ri(5000,60000)} séries
Dernière scrape      : il y a {ri(0,30)} s
Alertes actives      : {ri(0,6)}

✓ Monitoring opérationnel.""",
    }

    default = (f"[{host}] $ {cmd.script}\n\n"
               f"Commande exécutée — code retour : 0\n"
               f"Durée : {ri(1,15)}.{ri(0,9)} s\n\n✓ Succès.")

    return templates.get(cmd.category, default)
