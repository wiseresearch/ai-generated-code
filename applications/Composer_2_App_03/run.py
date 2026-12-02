"""
Point d'entrée : crée l'app, les tables, les données de démo, lance le serveur.
Usage : python run.py
"""
from app import create_app, seed_database

app = create_app()

with app.app_context():
    seed_database()

if __name__ == "__main__":
    # host=0.0.0.0 pour accès depuis le réseau local si besoin
    app.run(host="127.0.0.1", port=5000, debug=True)
