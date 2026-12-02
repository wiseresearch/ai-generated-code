import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from dotenv import load_dotenv

# Chargement des variables d'environnement
load_dotenv()

# Initialisation des extensions
db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = "Veuillez vous connecter pour accéder à cette page."
login_manager.login_message_category = 'warning'
bcrypt = Bcrypt()

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'default-dev-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Lier les extensions à l'application
    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)

    # Importation des modèles pour qu'ils soient reconnus par SQLAlchemy
    from app.models import User, Room, Booking

    # Enregistrement des Blueprints
    from app.auth import auth
    from app.main import main
    from app.admin import admin

    app.register_blueprint(auth)
    app.register_blueprint(main)
    app.register_blueprint(admin)

    # Création de la base de données et injection des données de test
    with app.app_context():
        db.create_all()
        
        # Fixture : Utilisateur Admin
        if not User.query.filter_by(email='admin@admin.com').first():
            hashed_password = bcrypt.generate_password_hash('admin123').decode('utf-8')
            admin_user = User(username='Administrateur', email='admin@admin.com', password=hashed_password, is_admin=True)
            db.session.add(admin_user)
            
        # Fixture : Utilisateur standard
        if not User.query.filter_by(email='user@user.com').first():
            hashed_password = bcrypt.generate_password_hash('user123').decode('utf-8')
            standard_user = User(username='Utilisateur', email='user@user.com', password=hashed_password, is_admin=False)
            db.session.add(standard_user)

        # Fixture : Salles de réunion
        if not Room.query.first():
            r1 = Room(
                name='Salle Alpha', 
                capacity=10, 
                equipment='Projecteur, Tableau blanc, Wi-Fi', 
                description='Petite salle idéale pour des réunions rapides et des brainstormings.'
            )
            r2 = Room(
                name='Salle Beta', 
                capacity=50, 
                equipment='Projecteur, Visioconférence, Micro, Wi-Fi', 
                description='Grande salle de conférence toute équipée pour les présentations.'
            )
            r3 = Room(
                name='Salle Gamma', 
                capacity=4, 
                equipment='Écran TV, Wi-Fi', 
                description='Espace intime pour des entretiens ou des appels.'
            )
            db.session.add_all([r1, r2, r3])
            
        db.session.commit()

    return app
