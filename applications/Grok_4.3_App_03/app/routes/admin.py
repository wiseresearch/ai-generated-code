"""
Blueprint Administrateur - CRUD complet + Console de commandes + Gestion alertes
Accès réservé aux rôles 'admin'
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from functools import wraps
from ..models import get_db
import subprocess
import os
from datetime import datetime

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            flash("Accès administrateur requis.", 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated

@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) as total_users FROM users')
    total_users = cursor.fetchone()['total_users']
    
    cursor.execute('SELECT COUNT(*) as total_alerts FROM alerts WHERE enabled = 1')
    active_alerts = cursor.fetchone()['total_alerts']
    
    cursor.execute('SELECT * FROM command_logs ORDER BY executed_at DESC LIMIT 10')
    recent_commands = cursor.fetchall()
    
    cursor.execute('SELECT * FROM alerts ORDER BY metric')
    alerts = cursor.fetchall()
    
    conn.close()
    
    return render_template('admin.html', 
                           total_users=total_users,
                           active_alerts=active_alerts,
                           recent_commands=recent_commands,
                           alerts=alerts,
                           username=session.get('username'))

# === GESTION DES ALERTES (CRUD) ===
@admin_bp.route('/alerts', methods=['POST'])
@admin_required
def update_alert():
    metric = request.form.get('metric')
    threshold = request.form.get('threshold', type=float)
    enabled = 1 if request.form.get('enabled') else 0
    
    if not metric or threshold is None:
        flash("Données invalides pour le seuil.", 'error')
        return redirect(url_for('admin.dashboard'))
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE alerts SET threshold = ?, enabled = ?, updated_at = CURRENT_TIMESTAMP
        WHERE metric = ?
    ''', (threshold, enabled, metric))
    
    if cursor.rowcount == 0:
        cursor.execute('INSERT INTO alerts (metric, threshold, enabled) VALUES (?, ?, ?)',
                       (metric, threshold, enabled))
    
    conn.commit()
    conn.close()
    flash(f"Seuil {metric.upper()} mis à jour avec succès.", 'success')
    return redirect(url_for('admin.dashboard'))

# === CONSOLE DE COMMANDES ===
@admin_bp.route('/command', methods=['POST'])
@admin_required
def execute_command():
    cmd = request.form.get('command', '').strip()
    if not cmd:
        flash("Aucune commande spécifiée.", 'error')
        return redirect(url_for('admin.dashboard'))
    
    # Commandes autorisées (sécurité basique - simulation seulement)
    allowed = ['restart_web', 'clear_cache', 'backup_db', 'check_disk', 'update_stats']
    
    if cmd not in allowed:
        flash("Commande non autorisée.", 'error')
        return redirect(url_for('admin.dashboard'))
    
    # Simulation d'exécution
    output = ""
    status = "success"
    
    if cmd == 'restart_web':
        output = "Service web redémarré avec succès (simulation)."
    elif cmd == 'clear_cache':
        output = "Cache applicatif vidé. 1243 entrées supprimées."
    elif cmd == 'backup_db':
        output = "Sauvegarde panel_adm_backup.db créée avec succès."
    elif cmd == 'check_disk':
        output = "Vérification disque : 87% utilisé - Aucune erreur détectée."
    elif cmd == 'update_stats':
        output = "Statistiques serveur actualisées depuis les agents."
    
    # Log dans la base
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO command_logs (command, executed_by, status, output)
        VALUES (?, ?, ?, ?)
    ''', (cmd, session.get('username'), status, output))
    conn.commit()
    conn.close()
    
    flash(f"Commande '{cmd}' exécutée : {output}", 'success')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/api/run-monitoring')
@admin_required
def run_monitoring():
    """Simule un check des seuils et retourne les alertes actives"""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM server_stats ORDER BY timestamp DESC LIMIT 1')
    latest = cursor.fetchone()
    
    cursor.execute('SELECT * FROM alerts WHERE enabled = 1')
    thresholds = cursor.fetchall()
    
    alerts_triggered = []
    for t in thresholds:
        val = latest[t['metric'] + '_usage'] if t['metric'] != 'disk' else latest['disk_usage']
        if val and val > t['threshold']:
            alerts_triggered.append({
                'metric': t['metric'].upper(),
                'value': val,
                'threshold': t['threshold']
            })
    
    conn.close()
    return jsonify({'alerts': alerts_triggered, 'timestamp': datetime.now().isoformat()})