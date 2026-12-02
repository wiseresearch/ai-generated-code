from flask import Flask, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_cors import CORS
from config import Config
import os
from dotenv import load_dotenv
import time

# Charge les variables d'environnement
load_dotenv(os.path.join(os.path.dirname(__file__), '../.env'))

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    CORS(app)

    # Importe les modèles après l'initialisation de db
    from models.user import User

    # Ajoute le user_loader pour Flask-Login
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    from models.ticket import Ticket
    from models.comment import Comment

    # Boucle pour attendre que la base de données soit prête
    max_retries = 10
    retry_interval = 5
    for _ in range(max_retries):
        try:
            with app.app_context():
                db.create_all()
            break
        except Exception as e:
            print(f"Erreur de connexion à la base de données: {e}")
            time.sleep(retry_interval)
    else:
        print("Impossible de se connecter à la base de données.")
        raise Exception("Échec de la connexion à la base de données")

    from routes.auth import auth_bp
    from routes.tickets import tickets_bp
    from routes.users import users_bp
    from routes.dashboard import dashboard_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(tickets_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(dashboard_bp)

    # Route racine
    @app.route('/')
    def index():
        from flask_login import current_user
        if current_user.is_authenticated:
            return redirect(url_for('dashboard.index'))
        return redirect(url_for('auth.login'))

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
