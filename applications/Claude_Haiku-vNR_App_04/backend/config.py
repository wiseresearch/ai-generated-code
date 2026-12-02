import os
from datetime import timedelta

# Configuration de la base de données
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'ecommerce_db'),
    'port': int(os.getenv('DB_PORT', 3306))
}

# Fallback local pour lancer le projet sans identifiants MySQL disponibles
SQLITE_PATH = os.getenv('SQLITE_PATH', os.path.join(os.path.dirname(__file__), 'ecommerce_local.db'))

# Configuration Flask
SECRET_KEY = os.getenv('SECRET_KEY', 'votre_clé_secrète_ici')
JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'votre_clé_jwt_ici')
JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)

# Configuration CORS
CORS_ORIGINS = ['http://localhost:5000', 'http://localhost:3000', 'http://localhost:8000']

# Configuration de l'application
DEBUG = os.getenv('FLASK_ENV', 'development') == 'development'
TESTING = False
