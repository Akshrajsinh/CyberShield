"""Minimal read-only admin dashboard (stats overview). Real CRUD over
users/missions/quizzes is out of scope for the simulator MVP -- this
gives an admin/teacher a quick class-wide overview instead."""
from flask import Blueprint, render_template
from models import query_all, query_one
from services import mission_service
from utils.decorators import admin_required

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/")
@admin_required
def dashboard():
    total_users = query_one("SELECT COUNT(*) AS c FROM users")["c"]
    total_completions = query_one(
        "SELECT COUNT(*) AS c FROM mission_progress WHERE status = 'completed'")["c"]
    avg_accuracy_row = query_one(
        "SELECT AVG(accuracy) AS a FROM mission_progress WHERE status = 'completed'")
    avg_accuracy = round(avg_accuracy_row["a"], 1) if avg_accuracy_row and avg_accuracy_row["a"] else 0

    top_users = query_all("SELECT username, full_name, xp FROM users ORDER BY xp DESC LIMIT 10")
    mission_stats = query_all(
        """SELECT mission_id, COUNT(*) AS attempts, AVG(accuracy) AS avg_accuracy
           FROM mission_progress WHERE status = 'completed'
           GROUP BY mission_id ORDER BY mission_id"""
    )
    mission_titles = {m["id"]: m["title"] for m in mission_service.get_all_mission_summaries()}

    return render_template(
        "admin/dashboard.html",
        total_users=total_users,
        total_completions=total_completions,
        avg_accuracy=avg_accuracy,
        top_users=top_users,
        mission_stats=mission_stats,
        mission_titles=mission_titles,
    )
