"""
Blueprint Main — Page d'accueil publique et tableau de bord.
"""
from flask import render_template, redirect, url_for
from flask_login import login_required, current_user

from . import main_bp
from ..models import User, AuditLog, Document


@main_bp.route('/')
def index():
    stats = None
    if current_user.is_authenticated and current_user.is_admin:
        stats = {
            'total_users':    User.query.count(),
            'active_users':   User.query.filter_by(is_active=True).count(),
            'total_docs':     Document.query.count(),
            'recent_actions': AuditLog.query.count(),
        }
    return render_template('index.html', stats=stats)


@main_bp.route('/dashboard')
@login_required
def dashboard():
    """Redirige vers la vue appropriée selon le rôle."""
    if current_user.is_admin or current_user.is_technicien:
        return redirect(url_for('users.list_users'))
    # Employé → son propre profil
    return redirect(url_for('users.view_user', user_id=current_user.id))
