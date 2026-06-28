import time
from flask import Blueprint, render_template, g, abort, redirect, url_for, flash, request, jsonify, session
from services import mission_service, score_service
from models import mission as mission_model
from utils.decorators import login_required

bp = Blueprint("investigation", __name__, url_prefix="/investigation")


def _check_unlocked(user_id, mission_id):
    missions = mission_service.get_missions_with_progress(user_id)
    summary = next((m for m in missions if m["id"] == mission_id), None)
    if not summary:
        return None
    return summary


@bp.route("/<int:mission_id>/play")
@login_required
def play(mission_id):
    summary = _check_unlocked(g.user.id, mission_id)
    if not summary:
        abort(404)
    if summary["status"] == "locked":
        flash("This mission is still locked. Complete the previous case first, Investigator.", "warning")
        return redirect(url_for("missions.mission_list"))

    mission = mission_service.get_mission(mission_id)
    mission_model.start_mission(g.user.id, mission_id)
    session[f"mission_{mission_id}_start_time"] = time.time()

    return render_template("missions/collect_evidence.html", mission=mission, summary=summary)


@bp.route("/<int:mission_id>/submit", methods=["POST"])
@login_required
def submit(mission_id):
    mission_raw = mission_service.get_mission_raw(mission_id)
    if not mission_raw:
        return jsonify({"error": "Mission not found"}), 404

    payload = request.get_json(silent=True) or {}
    evidence_clicks = payload.get("evidence_clicks", {})
    quiz_answers = payload.get("quiz_answers", [])

    start_time = session.pop(f"mission_{mission_id}_start_time", None)
    if start_time is not None:
        time_taken = int(time.time() - start_time)
    else:
        time_taken = int(payload.get("time_taken_seconds", 0))
    time_taken = max(1, min(time_taken, 3600))

    result = score_service.submit_mission(
        g.user, mission_id, evidence_clicks, quiz_answers, time_taken
    )
    if result is None:
        return jsonify({"error": "Could not grade mission"}), 400

    return jsonify(result)
