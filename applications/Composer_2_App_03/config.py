"""
Configuration de l'application (variables d'environnement).
"""
import os
from pathlib import Path

from dotenv import load_dotenv

# Charge .env depuis la racine du projet
_BASE_DIR = Path(__file__).resolve().parent
load_dotenv(_BASE_DIR / ".env")


class Config:
    """Configuration par défaut."""

    SECRET_KEY = os.environ.get("SECRET_KEY") or "change-me-in-production"
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or (
        "sqlite:///" + str(_BASE_DIR / "boutique.db")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Session persistante (navigateur fermé = déconnexion sauf si remember)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
