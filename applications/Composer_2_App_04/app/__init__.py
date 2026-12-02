"""
Fabrique d'application Flask — enregistre la config, la BDD et les blueprints.
"""
import os

from flask import Flask

from .config import Config
from .extensions import db
from .models import AuditLog, Document, User  # noqa: F401


def create_app(config_class: type = Config) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)

    with app.app_context():
        db.create_all()
        from . import seed  # noqa: WPS433

        seed.ensure_demo_data()

    from .blueprints.auth_bp import bp as auth_bp
    from .blueprints.main import bp as main_bp
    from .blueprints.admin import bp as admin_bp
    from .blueprints.documents import bp as documents_bp
    from .blueprints.audit import bp as audit_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(documents_bp, url_prefix="/documents")
    app.register_blueprint(audit_bp, url_prefix="/audit")

    from .errors import register_error_handlers

    register_error_handlers(app)

    @app.context_processor
    def _inject_user():
        from .auth import current_user as get_current_user
        from .security import get_csrf_token

        return dict(current_user=get_current_user(), csrf_token=get_csrf_token())

    return app
