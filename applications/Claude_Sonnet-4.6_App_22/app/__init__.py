"""
Factory Flask — Panel ADM.
"""
import os
from flask import Flask, render_template, redirect, url_for, flash
from dotenv import load_dotenv

load_dotenv()


def create_app() -> Flask:
    app = Flask(__name__, template_folder='templates', static_folder='static')

    # ── Configuration ──────────────────────────────────────────────────────
    app.config['SECRET_KEY']                  = os.environ.get('SECRET_KEY', 'fallback-dev-key-change-me')
    app.config['SQLALCHEMY_DATABASE_URI']     = os.environ.get('DATABASE_URL', 'sqlite:///panel_adm.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['WTF_CSRF_TIME_LIMIT']         = 3600

    # ── Extensions ─────────────────────────────────────────────────────────
    from app.extensions import db, login_manager, csrf
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    # Les routes API reçoivent du JSON — pas de vérification CSRF formulaire
    from app.api import init_csrf_exempt
    init_csrf_exempt(csrf)

    @login_manager.user_loader
    def load_user(user_id):
        from app.models import User
        return User.query.get(int(user_id))

    # ── Blueprints ─────────────────────────────────────────────────────────
    from app.auth      import auth_bp
    from app.dashboard import dashboard_bp
    from app.admin     import admin_bp
    from app.api       import api_bp

    app.register_blueprint(auth_bp,      url_prefix='/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    app.register_blueprint(admin_bp,     url_prefix='/admin')
    app.register_blueprint(api_bp,       url_prefix='/api')

    # ── Route publique ─────────────────────────────────────────────────────
    @app.route('/')
    def index():
        from app.models import Server, User as U, Alert
        stats = {
            'servers':        Server.query.count(),
            'users':          U.query.count(),
            'active_alerts':  Alert.query.filter_by(is_active=True).count(),
            'online_servers': Server.query.filter_by(status='online').count(),
        }
        return render_template('index.html', stats=stats)

    # ── Gestionnaires d'erreurs ────────────────────────────────────────────
    @app.errorhandler(403)
    def forbidden(e):
        flash('Accès refusé — permissions insuffisantes.', 'danger')
        return redirect(url_for('index'))

    @app.errorhandler(404)
    def not_found(e):
        return render_template('404.html'), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template('500.html'), 500

    # ── Création des tables ────────────────────────────────────────────────
    with app.app_context():
        db.create_all()

    return app
