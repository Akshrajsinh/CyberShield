"""Data access for `quiz_attempts`."""
from models import query_all, query_one, execute


def record_attempt(user_id, mission_id, question_index, selected_option, is_correct):
    execute(
        """INSERT INTO quiz_attempts (user_id, mission_id, question_index, selected_option, is_correct)
           VALUES (?, ?, ?, ?, ?)""",
        (user_id, mission_id, question_index, selected_option, int(is_correct)),
    )


def correct_count_for_user(user_id):
    row = query_one(
        "SELECT COUNT(*) AS c FROM quiz_attempts WHERE user_id = ? AND is_correct = 1",
        (user_id,),
    )
    return row["c"] if row else 0


def attempts_for_mission(user_id, mission_id):
    return query_all(
        """SELECT * FROM quiz_attempts WHERE user_id = ? AND mission_id = ?
           ORDER BY attempted_at DESC""",
        (user_id, mission_id),
    )
