"""
Script d'initialisation de la base de données SQLite.
Crée les tables et insère des données de démonstration (produits, utilisateurs).
"""

import os
from werkzeug.security import generate_password_hash
from app import create_app, db
from app.models import User, Product, CartItem

def init_database():
    """Initialise la base de données et ajoute des fixtures."""
    app = create_app()
    
    with app.app_context():
        # Créer toutes les tables (le dossier instance est déjà créé par create_app)
        db.create_all()
        
        # Vérifier si des données existent déjà
        if User.query.first():
            print("ℹ️  Base de données déjà initialisée.")
            return
        
        print("📦 Création des données de démonstration...")
        
        # === UTILISATEURS ===
        admin = User(
            email='admin@shop.com',
            password_hash=generate_password_hash('admin123'),
            name='Administrateur',
            is_admin=True
        )
        
        user = User(
            email='user@shop.com',
            password_hash=generate_password_hash('user123'),
            name='Jean Dupont',
            is_admin=False
        )
        
        db.session.add_all([admin, user])
        db.session.commit()
        
        # === PRODUITS (10 produits de démo) ===
        products = [
            Product(
                name='Casque Audio Bluetooth Pro',
                description='Casque sans fil premium avec réduction de bruit active, autonomie 30h.',
                price=129.99,
                stock=25,
                image_url='https://picsum.photos/id/1015/300/200'
            ),
            Product(
                name='Montre Connectée Sport',
                description='Suivi cardiaque, GPS intégré, étanche jusqu\'à 50m. Batterie 14 jours.',
                price=89.50,
                stock=40,
                image_url='https://picsum.photos/id/1018/300/200'
            ),
            Product(
                name='Clavier Mécanique RGB',
                description='Clavier gaming 87 touches, switches Cherry MX Red, éclairage RGB.',
                price=75.00,
                stock=15,
                image_url='https://picsum.photos/id/1060/300/200'
            ),
            Product(
                name='Souris Gaming Sans Fil',
                description='Capteur 16000 DPI, 8 boutons programmables, batterie 70h.',
                price=49.99,
                stock=60,
                image_url='https://picsum.photos/id/201/300/200'
            ),
            Product(
                name='Écouteurs True Wireless',
                description='Réduction de bruit, micro intégré, charge sans fil, IPX5.',
                price=59.90,
                stock=33,
                image_url='https://picsum.photos/id/251/300/200'
            ),
            Product(
                name='Webcam 4K Ultra HD',
                description='Capteur Sony, autofocus, micro stéréo, trépied inclus.',
                price=119.00,
                stock=12,
                image_url='https://picsum.photos/id/180/300/200'
            ),
            Product(
                name='Enceinte Portable Bluetooth',
                description='Son 360°, autonomie 20h, résistante à l\'eau IP67.',
                price=65.00,
                stock=28,
                image_url='https://picsum.photos/id/292/300/200'
            ),
            Product(
                name='Tablette Graphique 10"',
                description='Surface active 10 pouces, 8192 niveaux de pression, stylet inclus.',
                price=95.00,
                stock=18,
                image_url='https://picsum.photos/id/312/300/200'
            ),
            Product(
                name='SSD Externe 1To',
                description='Vitesse jusqu\'à 1050 Mo/s, USB-C 3.2, châssis aluminium.',
                price=109.99,
                stock=45,
                image_url='https://picsum.photos/id/160/300/200'
            ),
            Product(
                name='Lampe de Bureau LED',
                description='Contrôle tactile, 5 modes, température de couleur réglable, USB.',
                price=34.50,
                stock=50,
                image_url='https://picsum.photos/id/106/300/200'
            ),
        ]
        
        db.session.add_all(products)
        db.session.commit()
        
        print("✅ 2 utilisateurs créés (admin + user)")
        print("✅ 10 produits de démonstration ajoutés")
        print("✅ Base de données prête !")