"""Modèles ORM — utilisateurs, services surveillés, échantillons métriques, alertes, journaux."""
from __future__ import annotations

from datetime import datetime

from flask_login import UserMixin

from app.extensions import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    alert_thresholds = db.relationship("AlertThreshold", backref="author", lazy="dynamic")
    maintenance_logs = db.relationship("MaintenanceLog", backref="user", lazy="dynamic")


class MonitoredService(db.Model):
    """Ressource principale : service applicatif surveillé (CRUD admin)."""

    __tablename__ = "monitored_services"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    slug = db.Column(db.String(80), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, default="")
    status = db.Column(db.String(32), default="running", nullable=False)  # running, stopped, degraded
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class SystemMetricSample(db.Model):
    """Échantillons horodatés pour graphiques (CPU, mémoire, disque, requêtes/min)."""

    __tablename__ = "system_metric_samples"

    id = db.Column(db.Integer, primary_key=True)
    metric_key = db.Column(db.String(64), nullable=False, index=True)
    value = db.Column(db.Float, nullable=False)
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)


class AlertThreshold(db.Model):
    """Seuils critiques configurables par l'administrateur (persistés en SQLite)."""

    __tablename__ = "alert_thresholds"

    id = db.Column(db.Integer, primary_key=True)
    label = db.Column(db.String(120), nullable=False)
    metric_key = db.Column(db.String(64), nullable=False, index=True)
    # operator: 'gt' (>) ou 'lt' (<)
    operator = db.Column(db.String(8), nullable=False, default="gt")
    threshold_value = db.Column(db.Float, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_by_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class MaintenanceLog(db.Model):
    """Trace des actions console (redémarrages simulés, scripts de maintenance)."""

    __tablename__ = "maintenance_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    action_key = db.Column(db.String(64), nullable=False)
    status = db.Column(db.String(32), nullable=False)  # success, error, simulated
    message = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
