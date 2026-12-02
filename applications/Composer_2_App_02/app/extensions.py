"""
Extensions Flask centralisées (BDD, login, CSRF).
"""
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()


def bcrypt_init(app):
    """Attache des helpers hash sur l'app (pas de dépendance bcrypt externe)."""

    def hash_password(raw: str) -> str:
        return generate_password_hash(raw)

    def verify_password(stored: str, raw: str) -> bool:
        return check_password_hash(stored, raw)

    app.hash_password = hash_password  # type: ignore[attr-defined]
    app.verify_password = verify_password  # type: ignore[attr-defined]
