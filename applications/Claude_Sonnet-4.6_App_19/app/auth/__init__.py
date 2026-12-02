from flask import Blueprint

auth_bp = Blueprint('auth', __name__)

from . import routes  # noqa: F401, E402 — enregistre les routes sur auth_bp

__all__ = ['auth_bp']
