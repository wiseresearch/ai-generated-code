#!/usr/bin/env python
"""
Script de démarrage unique pour l'application Panel Adm
Exécutez: python run.py
"""
import os
import sys
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# Ajouter le dossier courant au path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, init_db, seed_demo_data

if __name__ == '__main__':
    app = create_app()
    
    # Initialiser la base de données et les données de démo si nécessaire
    with app.app_context():
        init_db()
        seed_demo_data()
    
    print("=" * 60)
    print("🚀 Panel Adm - Tableau de bord administratif TI")
    print("=" * 60)
    print("Application démarrée avec succès !")
    print("URL: http://127.0.0.1:5000")
    print("\nComptes de démonstration:")
    print("  Admin  : admin / admin123")
    print("  User   : user1 / user123")
    print("=" * 60)
    
    app.run(host='127.0.0.1', port=5000, debug=True)