#!/usr/bin/env python3
"""
Point d'entrée principal de l'application e-commerce.
Démarre le serveur Flask avec initialisation automatique de la base de données.
"""

import os
from dotenv import load_dotenv
from app import create_app
from init_db import init_database

load_dotenv()

app = create_app()

if __name__ == '__main__':
    # Initialiser la base de données et les fixtures si nécessaire
    with app.app_context():
        init_database()
    
    print("\n" + "="*60)
    print("🛍️  BOUTIQUE EN LIGNE - APPLICATION E-COMMERCE")
    print("="*60)
    print("✅ Base de données initialisée avec données de démonstration")
    print("🌐 Application disponible sur : http://127.0.0.1:5000")
    print("👤 Compte Admin : admin@shop.com / admin123")
    print("👤 Compte User  : user@shop.com / user123")
    print("="*60 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
