"""
Peuplement de la base de données avec des données de démonstration.
Exécuter une seule fois : python seed.py
"""
from app import create_app, db
from app.models import User, Product, Order, OrderItem
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import random

app = create_app()

def seed():
    with app.app_context():
        db.drop_all()
        db.create_all()
        print("Base de données réinitialisée.")

        # ── Utilisateurs ──────────────────────────────────────────────
        admin = User(
            username='admin', email='admin@shop.fr',
            password_hash=generate_password_hash('Admin1234!'),
            is_admin=True, first_name='Super', last_name='Admin',
        )
        alice = User(
            username='alice', email='alice@example.com',
            password_hash=generate_password_hash('Alice1234!'),
            first_name='Alice', last_name='Dupont',
        )
        bob = User(
            username='bob', email='bob@example.com',
            password_hash=generate_password_hash('Bob1234!'),
            first_name='Bob', last_name='Martin',
        )
        db.session.add_all([admin, alice, bob])
        db.session.flush()

        # ── Produits ──────────────────────────────────────────────────
        products = [
            Product(name='Laptop Pro 15"',
                    description='Ordinateur portable haute performance, Intel i7, 16 Go RAM, SSD 512 Go.',
                    price=1299.99, stock=15, category='Informatique',
                    image_url='https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400&q=80'),
            Product(name='Smartphone UltraX',
                    description='Téléphone 5G, écran AMOLED 6,7", caméra 108 MP, batterie 5000 mAh.',
                    price=799.00, stock=30, category='Téléphonie',
                    image_url='https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400&q=80'),
            Product(name='Casque Audio Pro',
                    description='Casque sans fil ANC, autonomie 30h, Hi-Res Audio certifié.',
                    price=249.95, stock=50, category='Audio',
                    image_url='https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&q=80'),
            Product(name='Montre Connectée Sport',
                    description='Smartwatch GPS, suivi cardiaque 24h/24, IP68, autonomie 7 jours.',
                    price=179.00, stock=40, category='Wearables',
                    image_url='https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400&q=80'),
            Product(name='Tablette Graph 11"',
                    description='Tablette créative avec stylet inclus, OLED 120Hz, 8 Go RAM, 256 Go.',
                    price=649.00, stock=20, category='Informatique',
                    image_url='https://images.unsplash.com/photo-1585790050230-5dd28404ccb9?w=400&q=80'),
            Product(name='Enceinte Portable Boom',
                    description='Enceinte Bluetooth IPX7, son 360°, basses profondes, autonomie 24h.',
                    price=89.99, stock=60, category='Audio',
                    image_url='https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=400&q=80'),
            Product(name='Clavier Mécanique RGB',
                    description='Clavier gaming mécanique Cherry MX Red, rétroéclairage RGB, anti-ghosting.',
                    price=129.00, stock=25, category='Accessoires',
                    image_url='https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=400&q=80'),
            Product(name='Souris Ergonomique Pro',
                    description='Souris sans fil ergonomique, capteur 16000 DPI, 7 boutons programmables.',
                    price=79.99, stock=45, category='Accessoires',
                    image_url='https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=400&q=80'),
            Product(name='Webcam 4K StreamPro',
                    description='Webcam 4K 60fps, autofocus IA, correction lumière auto, micro stéréo.',
                    price=149.00, stock=35, category='Accessoires',
                    image_url='https://images.unsplash.com/photo-1611532736597-de2d4265fba3?w=400&q=80'),
            Product(name='SSD Externe 2 To',
                    description='SSD portable USB-C 2 To, 1050 Mo/s en lecture, résistant chocs IP55.',
                    price=189.95, stock=55, category='Stockage',
                    image_url='https://images.unsplash.com/photo-1597848212624-a19eb35e2651?w=400&q=80'),
            Product(name='Routeur WiFi 6E Mesh',
                    description='Routeur tri-bande WiFi 6E, couverture 300m², MU-MIMO 8x8.',
                    price=299.00, stock=18, category='Réseau',
                    image_url='https://images.unsplash.com/photo-1606904825846-647eb07f5be2?w=400&q=80'),
            Product(name='Imprimante Laser Couleur',
                    description='Laser couleur recto-verso automatique, WiFi, 25 pages/min, AirPrint.',
                    price=399.00, stock=10, category='Impression',
                    image_url='https://images.unsplash.com/photo-1612815154858-60aa4c59eaa6?w=400&q=80'),
        ]
        db.session.add_all(products)
        db.session.flush()

        # ── Commandes de démonstration ────────────────────────────────
        for user in [alice, bob]:
            for _ in range(3):
                p1 = random.choice(products)
                p2 = random.choice(products)
                q1, q2 = random.randint(1, 2), random.randint(1, 2)
                order = Order(
                    user_id=user.id,
                    total=round(p1.price * q1 + p2.price * q2, 2),
                    status=random.choice(['confirmée', 'expédiée', 'livrée']),
                    shipping_name=user.full_name,
                    shipping_address='12 Rue de la Paix',
                    shipping_city='Paris',
                    shipping_zip='75001',
                    created_at=datetime.utcnow() - timedelta(days=random.randint(1, 60)),
                )
                db.session.add(order)
                db.session.flush()
                db.session.add_all([
                    OrderItem(order_id=order.id, product_id=p1.id,
                              product_name=p1.name, quantity=q1, unit_price=p1.price),
                    OrderItem(order_id=order.id, product_id=p2.id,
                              product_name=p2.name, quantity=q2, unit_price=p2.price),
                ])

        db.session.commit()
        print("✓ Données de démonstration insérées !")
        print("─" * 45)
        print("  Admin  → admin@shop.fr    / Admin1234!")
        print("  Client → alice@example.com / Alice1234!")
        print("  Client → bob@example.com   / Bob1234!")

if __name__ == '__main__':
    seed()
