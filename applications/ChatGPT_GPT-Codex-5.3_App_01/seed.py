from .models import Product, User, db


def initialize_database(app):
    with app.app_context():
        db.create_all()

        if User.query.count() == 0:
            admin = User(username="admin", email="admin@shop.local", is_admin=True)
            admin.set_password("Admin123!")

            user = User(username="demo", email="demo@shop.local", is_admin=False)
            user.set_password("Demo123!")
            db.session.add_all([admin, user])

        if Product.query.count() == 0:
            products = [
                Product(
                    name="Casque Audio Pro",
                    description="Casque sans fil avec réduction active du bruit.",
                    price=149.99,
                    stock=15,
                ),
                Product(
                    name="Clavier Mecanique",
                    description="Clavier RGB compact, switches tactiles, format 75%.",
                    price=89.50,
                    stock=20,
                ),
                Product(
                    name="Souris Ergonomique",
                    description="Souris sans fil ergonomique avec batterie longue durée.",
                    price=39.90,
                    stock=35,
                ),
            ]
            db.session.add_all(products)

        db.session.commit()
