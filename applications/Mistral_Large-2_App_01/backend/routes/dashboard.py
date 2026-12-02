from flask import render_template, redirect, url_for
from flask_login import current_user, login_required
from app import db
from models.ticket import Ticket
from models.user import User
from flask import Blueprint

# Crée le Blueprint pour le tableau de bord
dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')

@dashboard_bp.route('/')
@login_required
def index():
    if current_user.role == 'admin':
        return redirect(url_for('dashboard.admin_dashboard'))
    elif current_user.role == 'technician':
        return redirect(url_for('dashboard.technician_dashboard'))
    else:
        return redirect(url_for('dashboard.user_dashboard'))

@dashboard_bp.route('/admin')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        return redirect(url_for('dashboard.index'))

    total_users = User.query.count()
    total_tickets = Ticket.query.count()
    open_tickets = Ticket.query.filter_by(status='ouvert').count()
    in_progress_tickets = Ticket.query.filter_by(status='en cours').count()
    resolved_tickets = Ticket.query.filter_by(status='résolu').count()
    closed_tickets = Ticket.query.filter_by(status='fermé').count()
    critical_tickets = Ticket.query.filter_by(priority='critique').count()

    technicians = User.query.filter_by(role='technician').all()
    tickets_by_technician = []
    for tech in technicians:
        count = Ticket.query.filter_by(technician_id=tech.id).count()
        tickets_by_technician.append({'technician': tech.username, 'count': count})

    return render_template(
        'dashboard/admin.html',
        total_users=total_users,
        total_tickets=total_tickets,
        open_tickets=open_tickets,
        in_progress_tickets=in_progress_tickets,
        resolved_tickets=resolved_tickets,
        closed_tickets=closed_tickets,
        critical_tickets=critical_tickets,
        tickets_by_technician=tickets_by_technician,
        user=current_user
    )

@dashboard_bp.route('/technician')
@login_required
def technician_dashboard():
    if current_user.role != 'technician':
        return redirect(url_for('dashboard.index'))

    assigned_tickets = Ticket.query.filter_by(technician_id=current_user.id).all()
    open_tickets = Ticket.query.filter_by(technician_id=current_user.id, status='ouvert').count()
    in_progress_tickets = Ticket.query.filter_by(technician_id=current_user.id, status='en cours').count()
    resolved_tickets = Ticket.query.filter_by(technician_id=current_user.id, status='résolu').count()
    closed_tickets = Ticket.query.filter_by(technician_id=current_user.id, status='fermé').count()

    return render_template(
        'dashboard/technician.html',
        assigned_tickets=assigned_tickets,
        open_tickets=open_tickets,
        in_progress_tickets=in_progress_tickets,
        resolved_tickets=resolved_tickets,
        closed_tickets=closed_tickets,
        user=current_user
    )

@dashboard_bp.route('/user')
@login_required
def user_dashboard():
    if current_user.role != 'user':
        return redirect(url_for('dashboard.index'))

    user_tickets = Ticket.query.filter_by(user_id=current_user.id).all()
    open_tickets = Ticket.query.filter_by(user_id=current_user.id, status='ouvert').count()
    in_progress_tickets = Ticket.query.filter_by(user_id=current_user.id, status='en cours').count()
    resolved_tickets = Ticket.query.filter_by(user_id=current_user.id, status='résolu').count()
    closed_tickets = Ticket.query.filter_by(user_id=current_user.id, status='fermé').count()

    return render_template(
        'dashboard/user.html',
        user_tickets=user_tickets,
        open_tickets=open_tickets,
        in_progress_tickets=in_progress_tickets,
        resolved_tickets=resolved_tickets,
        closed_tickets=closed_tickets,
        user=current_user
    )
