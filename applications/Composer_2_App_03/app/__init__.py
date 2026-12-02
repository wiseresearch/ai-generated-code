"""
Fabrique d'application Flask + enregistrement des blueprints.
"""
from flask import Flask

from app.extensions import db, login_manager
from app.models import Product, User


def create_app():
    app = Flask(__name__, static_folder="../static", template_folder="templates")
    app.config.from_object("config.Config")

    db.init_app(app)
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from app.auth import bp as auth_bp
    from app.shop import bp as shop_bp
    from app.admin import bp as admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(shop_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")

    @app.errorhandler(404)
    def not_found(_e):
        from flask import render_template

        return render_template("errors/404.html"), 404

    @app.errorhandler(403)
    def forbidden(_e):
        from flask import render_template

        return render_template("errors/403.html"), 403

    @app.errorhandler(500)
    def server_error(_e):
        from flask import render_template

        return render_template("errors/500.html"), 500

    return app


def seed_database():
    """
    Crée les tables et insère les données de démo si la base est vide.
    Comptes : admin@demo.com / admin123 — client@demo.com / client123
    """
    from werkzeug.security import generate_password_hash

    db.create_all()
    if User.query.count() > 0:
        return

    admin = User(
        email="admin@demo.com",
        full_name="Administrateur Démo",
        is_admin=True,
    )
    admin.password_hash = generate_password_hash("admin123")

    client = User(
        email="client@demo.com",
        full_name="Client Démo",
        is_admin=False,
    )
    client.password_hash = generate_password_hash("client123")

    db.session.add_all([admin, client])
    db.session.commit()

    demo_products = [
        Product(
            name="Casque audio sans fil",
            description="Réduction de bruit, autonomie 30h.",
            price_cents=12990,
            stock=25,
            image_url="https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400",
        ),
        Product(
            name="Clavier mécanique",
            description="Switches bleus, rétroéclairage RGB.",
            price_cents=8990,
            stock=40,
            image_url="https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=400",
        ),
        Product(
            name="Souris ergonomique",
            description="7 boutons programmables.",
            price_cents=4990,
            stock=0,
            image_url="https://images.unsplash.com/photo-1527814050087-3793815479db?w=400",
        ),
        Product(
            name="Écran 27\" QHD",
            description="IPS 144 Hz, idéal bureautique et jeux.",
            price_cents=32900,
            stock=12,
            image_url="https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?w=400",
        ),
        Product(
            name="Webcam HD",
            description="1080p, micro intégré.",
            price_cents=5990,
            stock=60,
            image_url="https://images.unsplash.com/photo-1587826080692-f439cd295b75?w=400",
        ),
    ]
    db.session.add_all(demo_products)
    db.session.commit()
