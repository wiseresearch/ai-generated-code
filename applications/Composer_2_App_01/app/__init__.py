"""Fabrique d'application Flask — enregistre blueprints et extensions."""
import os

from flask import Flask

from flask_wtf.csrf import CSRFProtect

from app.config import Config
from app.extensions import bcrypt_init, db, login_manager as lm

csrf = CSRFProtect()


def create_app(config_class: type[Config] | None = None) -> Flask:
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
        instance_relative_config=True,
    )
    app.config.from_object(config_class or Config)

    db.init_app(app)
    bcrypt_init(app)
    lm.init_app(app)
    csrf.init_app(app)
    lm.login_view = "auth.login"
    lm.login_message_category = "warning"

    from app.models import User

    @lm.user_loader
    def load_user(user_id: str):
        return db.session.get(User, int(user_id))

    from app.auth import bp as auth_bp
    from app.main import bp as main_bp
    from app.dashboard import bp as dash_bp
    from app.admin import bp as admin_bp
    from app.api import bp as api_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(dash_bp, url_prefix="/dashboard")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(api_bp, url_prefix="/api")

    return app
