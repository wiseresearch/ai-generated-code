import os
from dotenv import load_dotenv

# Charge les variables d'environnement
load_dotenv(os.path.join(os.path.dirname(__file__), '../.env'))

class Config:
    SECRET_KEY = os.getenv('FLASK_SECRET_KEY')
    SQLALCHEMY_DATABASE_URI = os.getenv('SQLALCHEMY_DATABASE_URI', 'postgresql://postgres:postgres@db:5432/support_tickets')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
