"""Lecture des métriques et évaluation des alertes (logique métier partagée)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from app.models import AlertThreshold, SystemMetricSample


@dataclass
class CurrentMetric:
    key: str
    value: float
    recorded_at: datetime | None


def latest_value(metric_key: str) -> CurrentMetric | None:
    row = (
        SystemMetricSample.query.filter_by(metric_key=metric_key)
        .order_by(SystemMetricSample.recorded_at.desc())
        .first()
    )
    if not row:
        return None
    return CurrentMetric(key=metric_key, value=row.value, recorded_at=row.recorded_at)


def evaluate_active_alerts() -> list[dict]:
    """Retourne la liste des alertes dont le seuil est dépassé (seuils actifs uniquement)."""
    fired: list[dict] = []
    thresholds = AlertThreshold.query.filter_by(is_active=True).all()
    for th in thresholds:
        cur = latest_value(th.metric_key)
        if not cur:
            continue
        ok = False
        if th.operator == "gt" and cur.value > th.threshold_value:
            ok = True
        elif th.operator == "lt" and cur.value < th.threshold_value:
            ok = True
        if ok:
            fired.append(
                {
                    "label": th.label,
                    "metric_key": th.metric_key,
                    "operator": th.operator,
                    "threshold": th.threshold_value,
                    "current": cur.value,
                    "recorded_at": cur.recorded_at.isoformat() if cur.recorded_at else None,
                }
            )
    return fired
