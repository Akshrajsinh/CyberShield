from flask import Blueprint, render_template, g, request, flash, redirect, url_for
from models import mission as mission_model
from models import certificate as certificate_model
from models import achievement as achievement_model
from services import mission_service
from utils.decorators import login_required
from utils.helpers import seconds_to_mmss

bp = Blueprint("dashboard", __name__)


@bp.route("/")
def landing():
    if g.get("user"):
        return redirect(url_for("dashboard.home"))
    return render_template("auth/login.html")


@bp.route("/dashboard")
@login_required
def home():
    user = g.user
    missions = mission_service.get_missions_with_progress(user.id)
    completed = [m for m in missions if m["status"] == "completed"]
    next_mission = next((m for m in missions if m["status"] == "unlocked"), None)
    certificates_count = certificate_model.count_for_user(user.id)
    recent_achievements = achievement_model.earned_for_user(user.id)[:4]
    total_time = sum(
        (mission_model.get_progress(user.id, m["id"])["time_taken_seconds"] or 0)
        if mission_model.get_progress(user.id, m["id"]) else 0
        for m in missions
    )

    return render_template(
        "dashboard/dashboard.html",
        missions=missions,
        completed_count=len(completed),
        total_missions=len(missions),
        next_mission=next_mission,
        certificates_count=certificates_count,
        recent_achievements=recent_achievements,
        total_time_label=seconds_to_mmss(total_time),
    )


@bp.route("/profile")
@login_required
def profile():
    user = g.user
    missions = mission_service.get_missions_with_progress(user.id)
    achievements = achievement_model.earned_for_user(user.id)
    return render_template("dashboard/profile.html", missions=missions, achievements=achievements)


@bp.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    if request.method == "POST":
        flash("Settings saved (demo only -- avatar & preference persistence can be wired up to the `users` table).", "info")
        return redirect(url_for("dashboard.settings"))
    return render_template("dashboard/settings.html")
