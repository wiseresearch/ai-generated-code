from datetime import datetime
from .db import execute


def add_audit_log(actor_id, target_user_id, action, details):
    execute(
        """INSERT INTO audit_logs (actor_id, target_user_id, action, details, created_at)
           VALUES (?, ?, ?, ?, ?)""",
        (actor_id, target_user_id, action, details, datetime.utcnow().isoformat()),
    )
