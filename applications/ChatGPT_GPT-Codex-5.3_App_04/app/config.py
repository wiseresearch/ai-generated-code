import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"
    DATABASE_PATH = os.getenv("DATABASE_PATH", "data/monitoring.db")
