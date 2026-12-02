import os

from dotenv import load_dotenv
from flask import Flask, render_template

from .admin.routes import admin_bp
from .auth.routes import auth_bp
from .main.routes import main_bp
from .models import db, login_manager
from .shop.routes import shop_bp
from .seed import initialize_database


def create_app():
    load_dotenv()
    app = Flask(__name__, instance_relative_config=False)

    app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "fallback-dev-secret")
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///shop.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Veuillez vous connecter pour continuer."
    login_manager.login_message_category = "warning"

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(shop_bp, url_prefix="/shop")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(_error):
        return render_template("errors/500.html"), 500

    initialize_database(app)
    return app
