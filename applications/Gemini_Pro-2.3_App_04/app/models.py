from app import db, login_manager
from flask_login import UserMixin
from datetime import datetime

# Chargeur d'utilisateur pour Flask-Login
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(db.Model, UserMixin):
    """ Modèle de l'utilisateur (Administrateur ou Standard) """
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(30), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AlertThreshold(db.Model):
    """ Modèle pour les seuils d'alerte configurés par l'administrateur """
    id = db.Column(db.Integer, primary_key=True)
    metric_name = db.Column(db.String(50), nullable=False) # ex: CPU, RAM, DISK
    threshold_value = db.Column(db.Float, nullable=False)  # ex: 90.0 (%)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)