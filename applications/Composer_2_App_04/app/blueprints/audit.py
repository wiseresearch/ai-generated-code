"""Blueprint : consultation du journal d'audit (personnel RH autorisé)."""
from flask import Blueprint, render_template

from ..auth import login_required, staff_only
from ..models import AuditLog

bp = Blueprint("audit", __name__)


@bp.route("/")
@login_required
@staff_only
def audit_list():
    logs = AuditLog.query.order_by(AuditLog.created_at.desc()).limit(500).all()
    return render_template("admin/audit.html", logs=logs)
