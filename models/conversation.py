"""Data access for `chat_logs` (Cyber Buddy chatbot)."""
from models import query_all, execute


def log_message(user_id, message, response, intent=None):
    execute(
        """INSERT INTO chat_logs (user_id, message, response, intent)
           VALUES (?, ?, ?, ?)""",
        (user_id, message, response, intent),
    )


def history_for_user(user_id, limit=30):
    rows = query_all(
        """SELECT * FROM chat_logs WHERE user_id = ?
           ORDER BY created_at DESC LIMIT ?""",
        (user_id, limit),
    )
    return list(reversed(rows))
