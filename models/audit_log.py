"""Data access for `audit_logs` (used by the admin dashboard)."""
from models import query_all, execute


def log_action(user_id, action, details=None):
    execute(
        "INSERT INTO audit_logs (user_id, action, details) VALUES (?, ?, ?)",
        (user_id, action, details),
    )


def recent(limit=100):
    return query_all("SELECT * FROM audit_logs ORDER BY created_at DESC LIMIT ?", (limit,))
