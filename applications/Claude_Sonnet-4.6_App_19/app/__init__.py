"""
Factory de l'application Flask — point d'entrée de la configuration.
"""
import os
from flask import Flask, render_template
from dotenv import load_dotenv

from .extensions import db, login_manager


def create_app():
    load_dotenv()

    app = Flask(__name__, instance_relative_config=True)

    # ── Configuration ──────────────────────────────────────────────────
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(
        app.instance_path, 'hr_portal.db'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), 'uploads'
    )
    app.config['MAX_CONTENT_LENGTH'] = int(
        os.environ.get('MAX_CONTENT_LENGTH', 16 * 1024 * 1024)  # 16 Mo
    )
    app.config['ALLOWED_EXTENSIONS'] = {'pdf'}

    # Créer les dossiers nécessaires
    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # ── Extensions ────────────────────────────────────────────────────
    db.init_app(app)
    login_manager.init_app(app)

    # ── Blueprints ────────────────────────────────────────────────────
    # Importés depuis chaque package (déclenche l'enregistrement des routes)
    from .auth import auth_bp
    from .main import main_bp
    from .users import users_bp
    from .documents import documents_bp
    from .audit import audit_bp

    app.register_blueprint(auth_bp,      url_prefix='/auth')
    app.register_blueprint(main_bp,      url_prefix='')
    app.register_blueprint(users_bp,     url_prefix='/users')
    app.register_blueprint(documents_bp, url_prefix='/documents')
    app.register_blueprint(audit_bp,     url_prefix='/audit')

    # ── Gestionnaires d'erreurs ───────────────────────────────────────
    @app.errorhandler(403)
    def forbidden(e):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(413)
    def too_large(e):
        return render_template('errors/413.html'), 413

    @app.errorhandler(500)
    def server_error(e):
        return render_template('errors/500.html'), 500

    return app
