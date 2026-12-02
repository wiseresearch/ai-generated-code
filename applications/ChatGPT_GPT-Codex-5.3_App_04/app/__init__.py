import os

from dotenv import load_dotenv
from flask import Flask, render_template

from .admin import admin_bp
from .api import api_bp
from .auth import auth_bp
from .config import Config
from .db import close_db, init_db
from .main import main_bp


def create_app():
    load_dotenv()
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(api_bp, url_prefix="/api")

    @app.errorhandler(404)
    def not_found(_):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(_):
        return render_template("500.html"), 500

    app.teardown_appcontext(close_db)

    with app.app_context():
        init_db()

    os.makedirs(app.instance_path, exist_ok=True)
    return app
