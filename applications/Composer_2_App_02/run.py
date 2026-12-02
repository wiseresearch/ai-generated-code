"""
Point d'entrée unique : installe les dépendances si besoin, initialise la BDD,
injecte les fixtures de démo, lance le serveur Flask.
Usage : python run.py
"""
import os
import subprocess
import sys


def main() -> None:
    root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(root)

    # Charge les variables d'environnement depuis .env
    try:
        from dotenv import load_dotenv

        load_dotenv(os.path.join(root, ".env"))
    except ImportError:
        pass

    os.makedirs(os.path.join(root, "instance"), exist_ok=True)

    # Optionnel : première exécution sans venv — tente pip install -r requirements.txt
    if os.environ.get("AUTO_PIP_INSTALL", "1") == "1":
        try:
            import flask  # noqa: F401
        except ImportError:
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
                cwd=root,
            )

    from app import create_app
    from app.extensions import db
    from app.seed import seed_demo_data

    app = create_app()
    with app.app_context():
        db.create_all()
        seed_demo_data()

    # Host 0.0.0.0 pour accès réseau local si besoin
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=True)


if __name__ == "__main__":
    main()
