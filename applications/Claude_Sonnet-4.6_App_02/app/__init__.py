from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Connectez-vous pour accéder à cette page.'
login_manager.login_message_category = 'warning'


def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    db.init_app(app)
    login_manager.init_app(app)

    from app.auth.routes  import auth_bp
    from app.shop.routes  import shop_bp
    from app.cart.routes  import cart_bp
    from app.admin.routes import admin_bp
    from app.user.routes  import user_bp

    app.register_blueprint(auth_bp,  url_prefix='/auth')
    app.register_blueprint(shop_bp)
    app.register_blueprint(cart_bp,  url_prefix='/cart')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(user_bp,  url_prefix='/user')

    with app.app_context():
        db.create_all()

    return app
