"""Configuration centralisée (secrets via variables d'environnement)."""
import os

from sqlalchemy.engine.url import URL, make_url

# Répertoire projet (parent de `app/`)
_BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
_INSTANCE_DIR = os.path.join(_BASE_DIR, "instance")
_DEFAULT_SQLITE = "sqlite:///" + os.path.join(_INSTANCE_DIR, "panel_adm.db").replace("\\", "/")


def _resolve_database_uri(uri: str) -> str:
    """Ancre les chemins SQLite relatifs (ex. sqlite:///instance/db.db) sur la racine du projet."""
    url = make_url(uri)
    if not (url.drivername or "").startswith("sqlite"):
        return uri
    if not url.database or url.database == ":memory:":
        return uri
    if os.path.isabs(url.database):
        return uri
    abs_db = os.path.normpath(os.path.join(_BASE_DIR, url.database))
    q = dict(url.query) if url.query else {}
    return URL.create(url.drivername, database=abs_db, query=q).render_as_string(hide_password=False)


class Config:
    SECRET_KEY = os.environ.get("FLASK_SECRET_KEY") or "dev-only-change-me"
    SQLALCHEMY_DATABASE_URI = _resolve_database_uri(os.environ.get("DATABASE_URL") or _DEFAULT_SQLITE)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = True
    DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
