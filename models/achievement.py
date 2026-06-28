"""Data access for `achievements` / `user_achievements`."""
from models import query_all, query_one, execute


def all_achievements():
    return query_all("SELECT * FROM achievements ORDER BY id")


def get_by_code(code):
    return query_one("SELECT * FROM achievements WHERE code = ?", (code,))


def earned_codes(user_id):
    rows = query_all(
        """SELECT a.code FROM user_achievements ua
           JOIN achievements a ON a.id = ua.achievement_id
           WHERE ua.user_id = ?""",
        (user_id,),
    )
    return {r["code"] for r in rows}


def earned_for_user(user_id):
    return query_all(
        """SELECT a.*, ua.earned_at FROM user_achievements ua
           JOIN achievements a ON a.id = ua.achievement_id
           WHERE ua.user_id = ? ORDER BY ua.earned_at DESC""",
        (user_id,),
    )


def award(user_id, code):
    """Award achievement `code` to user if not already earned. Returns the
    achievement row if newly awarded, else None."""
    ach = get_by_code(code)
    if not ach:
        return None
    if code in earned_codes(user_id):
        return None
    execute(
        "INSERT OR IGNORE INTO user_achievements (user_id, achievement_id) VALUES (?, ?)",
        (user_id, ach["id"]),
    )
    return ach
