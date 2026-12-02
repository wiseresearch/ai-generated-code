from flask import Blueprint

audit_bp = Blueprint('audit', __name__)

from . import routes  # noqa: F401, E402

__all__ = ['audit_bp']
