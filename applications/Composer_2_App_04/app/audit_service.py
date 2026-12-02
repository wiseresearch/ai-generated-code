"""
Écriture centralisée dans le journal d'audit (traçabilité des profils).
"""
from __future__ import annotations

from typing import Any

from flask import has_request_context, request

from .extensions import db
from .models import AuditLog, User


def write_audit(
    *,
    actor: User | None,
    target_user: User | None,
    action: str,
    field_name: str | None = None,
    old_value: Any = None,
    new_value: Any = None,
    message: str | None = None,
) -> None:
    """Enregistre une ligne d'audit (commit laissé à l'appelant)."""
    extra = ""
    if has_request_context() and request:
        extra = f" | IP={request.remote_addr} | path={request.path}"
    full_message = (message or "").strip() + extra

    def _s(v: Any) -> str | None:
        if v is None:
            return None
        return str(v)

    entry = AuditLog(
        actor_id=actor.id if actor else None,
        target_user_id=target_user.id if target_user else None,
        action=action,
        field_name=field_name,
        old_value=_s(old_value),
        new_value=_s(new_value),
        message=full_message or None,
    )
    db.session.add(entry)
