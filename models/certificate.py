"""Data access for `certificates`."""
from models import query_all, query_one, execute
from utils.security import generate_serial_number


def create_certificate(user_id, file_path, mission_id=None, certificate_type="mission"):
    serial = generate_serial_number()
    execute(
        """INSERT INTO certificates (user_id, mission_id, certificate_type, serial_number, file_path)
           VALUES (?, ?, ?, ?, ?)""",
        (user_id, mission_id, certificate_type, serial, file_path),
    )
    return query_one("SELECT * FROM certificates WHERE serial_number = ?", (serial,))


def get_for_user_mission(user_id, mission_id):
    return query_one(
        "SELECT * FROM certificates WHERE user_id = ? AND mission_id = ?",
        (user_id, mission_id),
    )


def get_master_certificate(user_id):
    return query_one(
        "SELECT * FROM certificates WHERE user_id = ? AND certificate_type = 'master'",
        (user_id,),
    )


def all_for_user(user_id):
    return query_all(
        "SELECT * FROM certificates WHERE user_id = ? ORDER BY issued_at DESC", (user_id,)
    )


def count_for_user(user_id):
    row = query_one("SELECT COUNT(*) AS c FROM certificates WHERE user_id = ?", (user_id,))
    return row["c"] if row else 0
