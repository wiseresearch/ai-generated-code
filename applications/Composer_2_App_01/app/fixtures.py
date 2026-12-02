"""
Données de démonstration — utilisateurs, services, échantillons métriques, seuils d'alerte.
Exécuté automatiquement au premier démarrage si la base est vide.
"""
from datetime import datetime, timedelta
import random

from app.extensions import db, hash_password
from app.models import AlertThreshold, MonitoredService, SystemMetricSample, User


def seed_if_empty() -> None:
    if User.query.first():
        return

    admin = User(
        username="admin",
        email="admin@demo.local",
        password_hash=hash_password("admin12345"),
        is_admin=True,
    )
    user = User(
        username="alice",
        email="alice@demo.local",
        password_hash=hash_password("alice12345"),
        is_admin=False,
    )
    db.session.add_all([admin, user])
    db.session.flush()

    services = [
        MonitoredService(name="API Gateway", slug="api-gateway", description="Point d'entrée HTTP principal.", status="running"),
        MonitoredService(name="Base de données", slug="database", description="SQLite / réplica logique.", status="running"),
        MonitoredService(name="Worker batch", slug="worker-batch", description="Traitement des files asynchrones.", status="degraded"),
    ]
    db.session.add_all(services)

    thresholds = [
        AlertThreshold(
            label="CPU critique",
            metric_key="cpu_percent",
            operator="gt",
            threshold_value=90.0,
            is_active=True,
            created_by_id=admin.id,
        ),
        AlertThreshold(
            label="Mémoire élevée",
            metric_key="mem_percent",
            operator="gt",
            threshold_value=85.0,
            is_active=True,
            created_by_id=admin.id,
        ),
        AlertThreshold(
            label="Disque presque plein",
            metric_key="disk_percent",
            operator="gt",
            threshold_value=95.0,
            is_active=True,
            created_by_id=admin.id,
        ),
    ]
    db.session.add_all(thresholds)

    # Génère 72 points par métrique (1 point / heure fictive en arrière)
    now = datetime.utcnow()
    metric_defs = [
        ("cpu_percent", 15, 95),
        ("mem_percent", 40, 88),
        ("disk_percent", 55, 82),
        ("requests_per_min", 200, 1200),
    ]
    samples = []
    for key, lo, hi in metric_defs:
        for i in range(72):
            t = now - timedelta(hours=71 - i)
            v = lo + (hi - lo) * (0.5 + 0.5 * random.random()) * (0.7 + 0.3 * random.random())
            samples.append(SystemMetricSample(metric_key=key, value=round(v, 2), recorded_at=t))
    db.session.add_all(samples)
    db.session.commit()
