"""
Application Factory pour Panel Adm
Séparation claire des responsabilités avec Blueprints
"""
import os
from flask import Flask
from dotenv import load_dotenv

load_dotenv()

def create_app():
    app = Flask(__name__, template_folder='templates', static_folder='static')
    
    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
    app.config['DATABASE'] = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                          os.getenv('DATABASE', 'panel_adm.db'))
    app.config['SESSION_COOKIE_HTTPONLY'] = True
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
    
    # Enregistrer les Blueprints
    from .routes.auth import auth_bp
    from .routes.dashboard import dashboard_bp
    from .routes.admin import admin_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(admin_bp)
    
    # Route racine publique
    @app.route('/')
    def index():
        from flask import render_template
        return render_template('index.html')
    
    # Gestionnaire d'erreurs global
    @app.errorhandler(404)
    def not_found(e):
        from flask import render_template
        return render_template('error.html', error="Page non trouvée", code=404), 404
    
    @app.errorhandler(500)
    def server_error(e):
        from flask import render_template
        return render_template('error.html', error="Erreur serveur interne", code=500), 500
    
    return app


# Exposer les fonctions d'initialisation DB pour l'import depuis app
from .models import init_db, seed_demo_data