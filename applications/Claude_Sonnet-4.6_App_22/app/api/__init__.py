from flask import Blueprint

api_bp = Blueprint('api', __name__)

from app.api import routes  # noqa: F401, E402


def init_csrf_exempt(csrf):
    """Exempte toutes les routes de ce blueprint de la vérification CSRF."""
    csrf.exempt(api_bp)
