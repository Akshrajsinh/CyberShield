"""
User model + data-access functions backed by the `users` table.

`User` is a thin read-only wrapper around a sqlite3.Row that adds a few
computed gameplay properties (rank, accuracy, etc). All writes go through
the module-level functions below (create_user, add_xp, ...).
"""
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from models import get_db, query_all, query_one, execute

# XP thresholds -> Investigator Rank (mirrors spec section 12: XP SYSTEM)
RANKS = [
    (0, "Trainee Investigator"),
    (150, "Junior Cyber Investigator"),
    (400, "Cyber Investigator"),
    (800, "Senior Investigator"),
    (1400, "Chief Investigator"),
    (2200, "Cyber Commander"),
    (3200, "CyberShield Legend"),
]


class User:
    def __init__(self, row):
        self._row = row

    def __getattr__(self, name):
        try:
            return self._row[name]
        except (IndexError, KeyError):
            raise AttributeError(name)

    @property
    def id(self):
        return self._row["id"]

    @property
    def is_authenticated(self):
        return True

    @property
    def is_active(self):
        return True

    @property
    def is_admin_user(self):
        return bool(self._row["is_admin"])

    @property
    def rank(self):
        return rank_for_xp(self._row["xp"])

    @property
    def next_rank_info(self):
        return next_rank_info(self._row["xp"])

    @property
    def completed_missions_count(self):
        return completed_missions_count(self.id)

    @property
    def accuracy(self):
        return accuracy_for_user(self.id)

    @property
    def progress_percent(self):
        return round((self.completed_missions_count / 15) * 100)

    def __repr__(self):
        return f"<User {self._row['username']}>"


def rank_for_xp(xp):
    current = RANKS[0][1]
    for threshold, name in RANKS:
        if xp >= threshold:
            current = name
        else:
            break
    return current


def next_rank_info(xp):
    for threshold, name in RANKS:
        if xp < threshold:
            return {"name": name, "xp_needed": threshold - xp, "threshold": threshold}
    return {"name": None, "xp_needed": 0, "threshold": RANKS[-1][0]}


def _row_to_user(row):
    return User(row) if row else None


def get_by_id(user_id):
    return _row_to_user(query_one("SELECT * FROM users WHERE id = ?", (user_id,)))


def get_by_username(username):
    return _row_to_user(query_one("SELECT * FROM users WHERE username = ?", (username,)))


def get_by_email(email):
    return _row_to_user(query_one("SELECT * FROM users WHERE email = ?", (email,)))


def create_user(username, email, full_name, password, is_admin=False):
    password_hash = generate_password_hash(password)
    cur = execute(
        """INSERT INTO users (username, email, full_name, password_hash, is_admin)
           VALUES (?, ?, ?, ?, ?)""",
        (username, email, full_name, password_hash, int(is_admin)),
    )
    return get_by_id(cur.lastrowid)


def verify_password(user, password):
    return check_password_hash(user._row["password_hash"], password)


def update_last_login(user_id):
    execute("UPDATE users SET last_login = ? WHERE id = ?",
             (datetime.utcnow().isoformat(), user_id))


def add_xp(user_id, amount):
    execute("UPDATE users SET xp = xp + ? WHERE id = ?", (amount, user_id))
    row = query_one("SELECT xp FROM users WHERE id = ?", (user_id,))
    return row["xp"] if row else 0


def leaderboard(limit=50):
    rows = query_all(
        """SELECT * FROM users ORDER BY xp DESC, id ASC LIMIT ?""", (limit,)
    )
    return [User(r) for r in rows]


def completed_missions_count(user_id):
    row = query_one(
        "SELECT COUNT(*) AS c FROM mission_progress WHERE user_id = ? AND status = 'completed'",
        (user_id,),
    )
    return row["c"] if row else 0


def accuracy_for_user(user_id):
    row = query_one(
        """SELECT COUNT(*) AS total, SUM(is_correct) AS correct
           FROM quiz_attempts WHERE user_id = ?""",
        (user_id,),
    )
    if not row or not row["total"]:
        return 0.0
    correct = row["correct"] or 0
    return round((correct / row["total"]) * 100, 1)
