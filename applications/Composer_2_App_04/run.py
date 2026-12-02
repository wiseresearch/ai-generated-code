"""
Point d'entrée unique : lance le serveur de développement.
Usage : python run.py
"""
import os

from app import create_app

app = create_app()


if __name__ == "__main__":
    # Crée les dossiers nécessaires au premier lancement
    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    app.run(host="127.0.0.1", port=5000, debug=True)
