"""
Configuration chargée depuis les variables d'environnement (.env).
"""
import os

from sqlalchemy.engine.url import URL, make_url

# Racine du dépôt (parent du paquet `app/`) — les chemins SQLite relatifs y sont ancrés.
_BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def _resolve_database_uri(uri: str) -> str:
    """
    sqlite:///chemin/relatif dépend du répertoire courant du processus, ce qui casse
    run.sh / IDE si le cwd n'est pas la racine du projet. On résout donc les chemins
    relatifs depuis _BASE_DIR.
    """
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


_DEFAULT_SQLITE = "sqlite:///" + os.path.join(_BASE_DIR, "instance", "reservations.db").replace("\\", "/")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-only-change-me"
    SQLALCHEMY_DATABASE_URI = _resolve_database_uri(os.environ.get("DATABASE_URL") or _DEFAULT_SQLITE)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
