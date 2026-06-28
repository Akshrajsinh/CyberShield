"""
Data access for `mission_progress` -- the player's state/result on each
mission. The mission *content* (story, evidence, quiz) is static JSON
loaded by services/mission_service.py, not stored here.
"""
from datetime import datetime
from models import get_db, query_all, query_one, execute


def get_progress(user_id, mission_id):
    return query_one(
        "SELECT * FROM mission_progress WHERE user_id = ? AND mission_id = ?",
        (user_id, mission_id),
    )


def get_all_progress(user_id):
    rows = query_all(
        "SELECT * FROM mission_progress WHERE user_id = ? ORDER BY mission_id",
        (user_id,),
    )
    return {row["mission_id"]: row for row in rows}


def ensure_progress_row(user_id, mission_id, status="locked"):
    existing = get_progress(user_id, mission_id)
    if existing:
        return existing
    execute(
        """INSERT INTO mission_progress (user_id, mission_id, status)
           VALUES (?, ?, ?)""",
        (user_id, mission_id, status),
    )
    return get_progress(user_id, mission_id)


def set_status(user_id, mission_id, status):
    ensure_progress_row(user_id, mission_id)
    execute(
        "UPDATE mission_progress SET status = ? WHERE user_id = ? AND mission_id = ?",
        (status, user_id, mission_id),
    )


def start_mission(user_id, mission_id):
    ensure_progress_row(user_id, mission_id, status="unlocked")
    execute(
        """UPDATE mission_progress
           SET status = 'in_progress', started_at = ?, attempts = attempts + 1
           WHERE user_id = ? AND mission_id = ?""",
        (datetime.utcnow().isoformat(), user_id, mission_id),
    )


def complete_mission(user_id, mission_id, score, xp_earned, accuracy, stars,
                      time_taken_seconds, evidence_found, evidence_total):
    ensure_progress_row(user_id, mission_id)
    row = get_progress(user_id, mission_id)
    best_score = max(score, row["score"] or 0)
    best_stars = max(stars, row["stars"] or 0)
    execute(
        """UPDATE mission_progress
           SET status = 'completed', score = ?, xp_earned = xp_earned + ?,
               accuracy = ?, stars = ?, time_taken_seconds = ?,
               evidence_found = ?, evidence_total = ?, completed_at = ?
           WHERE user_id = ? AND mission_id = ?""",
        (best_score, xp_earned, accuracy, best_stars, time_taken_seconds,
         evidence_found, evidence_total, datetime.utcnow().isoformat(),
         user_id, mission_id),
    )


def unlock_mission(user_id, mission_id):
    row = get_progress(user_id, mission_id)
    if row is None:
        execute(
            "INSERT INTO mission_progress (user_id, mission_id, status) VALUES (?, ?, 'unlocked')",
            (user_id, mission_id),
        )
    elif row["status"] == "locked":
        execute(
            "UPDATE mission_progress SET status = 'unlocked' WHERE user_id = ? AND mission_id = ?",
            (user_id, mission_id),
        )


def perfect_mission_count(user_id):
    row = query_one(
        "SELECT COUNT(*) AS c FROM mission_progress WHERE user_id = ? AND accuracy >= 100",
        (user_id,),
    )
    return row["c"] if row else 0


def fast_mission_count(user_id, threshold_seconds):
    row = query_one(
        """SELECT COUNT(*) AS c FROM mission_progress
           WHERE user_id = ? AND status = 'completed'
           AND time_taken_seconds > 0 AND time_taken_seconds <= ?""",
        (user_id, threshold_seconds),
    )
    return row["c"] if row else 0
