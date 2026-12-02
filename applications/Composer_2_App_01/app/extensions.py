"""Extensions partagées (SQLAlchemy, Login, hachage mots de passe)."""
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()
login_manager = LoginManager()


def bcrypt_init(app):
    """Compatibilité avec un nom type 'bcrypt' — utilise Werkzeug (pas de dépendance native)."""
    app.config.setdefault("PASSWORD_HASH_METHOD", "pbkdf2:sha256")


def hash_password(raw: str) -> str:
    return generate_password_hash(raw)


def verify_password(hash_value: str, raw: str) -> bool:
    return check_password_hash(hash_value, raw)
