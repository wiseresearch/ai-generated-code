#!/usr/bin/env python3
"""
Point d'entrée unique : initialise la base, charge les fixtures si besoin, lance le serveur.
Usage : python run.py
"""
import os

_ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(_ROOT)

from dotenv import load_dotenv

load_dotenv(os.path.join(_ROOT, ".env"))

from app import create_app  # noqa: E402
from app.extensions import db  # noqa: E402
from app.fixtures import seed_if_empty  # noqa: E402


def main() -> None:
    from app.config import _INSTANCE_DIR

    os.makedirs(_INSTANCE_DIR, exist_ok=True)
    app = create_app()
    with app.app_context():
        db.create_all()
        seed_if_empty()
    # host 0.0.0.0 pour accès réseau local si besoin
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=app.config.get("DEBUG", False))


if __name__ == "__main__":
    main()
