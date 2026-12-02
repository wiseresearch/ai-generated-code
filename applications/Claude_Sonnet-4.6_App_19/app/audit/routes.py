"""
Blueprint Audit — Journal des actions (accessible aux admins uniquement).
"""
import json
from flask import render_template, request
from flask_login import login_required

from . import audit_bp
from ..models import AuditLog, User
from ..utils import admin_required
from ..extensions import db


@audit_bp.route('/')
@login_required
@admin_required
def audit_log():
    page = request.args.get('page', 1, type=int)
    action_filter = request.args.get('action', '')
    user_filter = request.args.get('user_id', '', type=str)

    query = AuditLog.query

    if action_filter:
        query = query.filter_by(action=action_filter)
    if user_filter.isdigit():
        query = query.filter(
            db.or_(
                AuditLog.target_user_id == int(user_filter),
                AuditLog.performed_by_id == int(user_filter),
            )
        )

    logs = query.order_by(AuditLog.timestamp.desc()).paginate(
        page=page, per_page=25, error_out=False
    )

    # Décode les détails JSON pour affichage
    decoded_logs = []
    for log in logs.items:
        details = {}
        if log.details:
            try:
                details = json.loads(log.details)
            except (json.JSONDecodeError, TypeError):
                details = {'raw': log.details}
        decoded_logs.append({'log': log, 'details': details})

    users_list = User.query.order_by(User.last_name).all()
    action_choices = list(AuditLog.ACTION_LABELS.keys())

    return render_template(
        'audit/log.html',
        logs=logs,
        decoded_logs=decoded_logs,
        users_list=users_list,
        action_filter=action_filter,
        user_filter=user_filter,
        action_choices=action_choices,
        action_labels=AuditLog.ACTION_LABELS,
    )
