import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "Veuillez vous connecter pour accéder à cette page."
login_manager.login_message_category = "warning"


def create_app(config_name="default"):
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(config[config_name])

    if not os.environ.get("DATABASE_URL"):
        instance_path = os.path.abspath(os.path.join(app.root_path, "..", "instance"))
        os.makedirs(instance_path, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)

    from app.auth import auth as auth_bp
    from app.main import main as main_bp
    from app.reservations import reservations as reservations_bp
    from app.admin import admin as admin_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(main_bp)
    app.register_blueprint(reservations_bp, url_prefix="/reservations")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    with app.app_context():
        db.create_all()

    return app
