"""
Factory d'application Flask.
Configure l'application, la base de données, les extensions et les blueprints.
"""

import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from dotenv import load_dotenv

# Extensions
db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    """Crée et configure l'application Flask."""
    load_dotenv()
    
    app = Flask(__name__, instance_relative_config=True)
    
    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-me')
    instance_path = app.instance_path
    os.makedirs(instance_path, exist_ok=True)
    
    # Toujours utiliser un chemin absolu pour la base de données SQLite
    # pour éviter les problèmes de CWD et de chemins relatifs
    default_db_path = os.path.join(instance_path, 'shop.db')
    db_uri = os.getenv('DATABASE_URI')
    
    if not db_uri or 'instance/shop.db' in db_uri or db_uri.startswith('sqlite:///instance'):
        # Utiliser le chemin absolu si aucun URI ou si c'est un chemin relatif
        db_uri = f'sqlite:///{default_db_path}'
    
    app.config['SQLALCHEMY_DATABASE_URI'] = db_uri
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialisation des extensions
    db.init_app(app)
    login_manager.init_app(app)
    
    # Configuration LoginManager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Veuillez vous connecter pour accéder à cette page.'
    login_manager.login_message_category = 'warning'
    
    @login_manager.user_loader
    def load_user(user_id):
        from app.models import User
        return User.query.get(int(user_id))
    
    # Enregistrement des blueprints
    from app.routes.auth import auth_bp
    from app.routes.main import main_bp
    from app.routes.cart import cart_bp
    from app.routes.admin import admin_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(admin_bp)
    
    # Filtre Jinja pour parser le JSON des commandes
    import json
    @app.template_filter('from_json')
    def from_json_filter(value):
        try:
            return json.loads(value)
        except:
            return []
    
    return app