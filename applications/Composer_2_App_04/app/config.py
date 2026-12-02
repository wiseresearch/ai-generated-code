"""
Configuration centralisée — secrets et chemins via variables d'environnement.
"""
import os

# Charge .env avant lecture des variables (priorité aux variables système si déjà définies).
try:
    from dotenv import load_dotenv

    _ENV_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".env"))
    load_dotenv(_ENV_PATH)
except ImportError:
    pass

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
_INSTANCE = os.path.join(_ROOT, "instance")
_DEFAULT_DB_PATH = os.path.join(_INSTANCE, "hr_portal.db")


def _sqlite_uri_from_path(path: str) -> str:
    """Construit une URI SQLite compatible Windows pour SQLAlchemy."""
    return "sqlite:///" + path.replace("\\", "/")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-only-secret-change-me"
    _db_url = os.environ.get("DATABASE_URL")
    if _db_url:
        SQLALCHEMY_DATABASE_URI = _db_url
    else:
        os.makedirs(_INSTANCE, exist_ok=True)
        SQLALCHEMY_DATABASE_URI = _sqlite_uri_from_path(_DEFAULT_DB_PATH)

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.abspath(
        os.path.join(_ROOT, os.environ.get("UPLOAD_FOLDER") or "uploads")
    )
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 Mo max pour les PDF
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
