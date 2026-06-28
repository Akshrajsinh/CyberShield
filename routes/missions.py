from flask import Blueprint, render_template, g, abort, redirect, url_for, flash
from services import mission_service
from models import mission as mission_model
from utils.decorators import login_required

bp = Blueprint("missions", __name__, url_prefix="/missions")


@bp.route("/")
@login_required
def mission_list():
    missions = mission_service.get_missions_with_progress(g.user.id)
    return render_template("missions/mission_list.html", missions=missions)


@bp.route("/<int:mission_id>")
@login_required
def mission_details(mission_id):
    missions = mission_service.get_missions_with_progress(g.user.id)
    summary = next((m for m in missions if m["id"] == mission_id), None)
    if not summary:
        abort(404)
    if summary["status"] == "locked":
        flash("This mission is still locked. Complete the previous case first, Investigator.", "warning")
        return redirect(url_for("missions.mission_list"))

    mission = mission_service.get_mission(mission_id)
    progress = mission_model.get_progress(g.user.id, mission_id)
    return render_template(
        "missions/mission_details.html", mission=mission, summary=summary, progress=progress
    )
