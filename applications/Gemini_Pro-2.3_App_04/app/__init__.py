from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
import os
from dotenv import load_dotenv

# Chargement des variables d'environnement depuis le fichier .env
load_dotenv()

# Initialisation des extensions Flask
db = SQLAlchemy()
login_manager = LoginManager()
bcrypt = Bcrypt()

def create_app():
    app = Flask(__name__)
    
    # Configuration de l'application
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'default_fallback_secret')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///monitor.db' # Base de données locale
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Liaison des extensions à l'application
    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    
    # Configuration du gestionnaire de connexion
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Veuillez vous connecter pour accéder à cette page.'
    login_manager.login_message_category = 'warning'

    # Enregistrement des Blueprints (Modules de routes)
    from app.routes.main import main
    from app.routes.auth import auth
    from app.routes.admin import admin

    app.register_blueprint(main)
    app.register_blueprint(auth)
    app.register_blueprint(admin)

    # Création de la base de données et des données de démonstration (Fixtures)
    with app.app_context():
        db.create_all()
        
        from app.models import User, AlertThreshold
        
        # Création de l'administrateur par défaut s'il n'existe pas
        if not User.query.filter_by(username='admin').first():
            hashed_pw = bcrypt.generate_password_hash('admin123').decode('utf-8')
            admin_user = User(username='admin', email='admin@monitor.ti', password=hashed_pw, is_admin=True)
            db.session.add(admin_user)
            
        # Création d'un utilisateur standard de test
        if not User.query.filter_by(username='user1').first():
            hashed_pw = bcrypt.generate_password_hash('user123').decode('utf-8')
            standard_user = User(username='user1', email='user1@monitor.ti', password=hashed_pw, is_admin=False)
            db.session.add(standard_user)
            
        # Création des seuils d'alerte par défaut
        if not AlertThreshold.query.first():
            t1 = AlertThreshold(metric_name='CPU', threshold_value=90.0)
            t2 = AlertThreshold(metric_name='RAM', threshold_value=85.0)
            db.session.add_all([t1, t2])
            
        db.session.commit()

    return app