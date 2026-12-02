"""
Blueprint Dashboard Utilisateur - Visualisation des données
Graphiques avec Chart.js (CDN) + statistiques
"""
from flask import Blueprint, render_template, session, redirect, url_for, jsonify
from ..models import get_db
from datetime import datetime

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated

@dashboard_bp.route('/')
@login_required
def index():
    conn = get_db()
    cursor = conn.cursor()
    
    # Dernières stats pour affichage
    cursor.execute('''
        SELECT * FROM server_stats 
        ORDER BY timestamp DESC LIMIT 12
    ''')
    stats = cursor.fetchall()
    
    # Stats globales
    cursor.execute('SELECT AVG(cpu_usage) as avg_cpu, MAX(cpu_usage) as max_cpu FROM server_stats')
    global_stats = cursor.fetchone()
    
    conn.close()
    
    return render_template('dashboard.html', 
                           stats=stats, 
                           global_stats=global_stats,
                           username=session.get('username'))

@dashboard_bp.route('/api/stats')
@login_required
def api_stats():
    """API pour les graphiques dynamiques"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT timestamp, cpu_usage, memory_usage, disk_usage, active_users 
        FROM server_stats 
        ORDER BY timestamp DESC LIMIT 24
    ''')
    rows = cursor.fetchall()
    conn.close()
    
    data = {
        'labels': [r['timestamp'] for r in reversed(rows)],
        'cpu': [r['cpu_usage'] for r in reversed(rows)],
        'memory': [r['memory_usage'] for r in reversed(rows)],
        'disk': [r['disk_usage'] for r in reversed(rows)],
        'users': [r['active_users'] for r in reversed(rows)]
    }
    return jsonify(data)