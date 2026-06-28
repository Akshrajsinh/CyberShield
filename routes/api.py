"""Small JSON helper endpoints used by dashboard charts etc."""
from flask import Blueprint, jsonify, g
from services import mission_service
from models import mission as mission_model
from utils.decorators import login_required

bp = Blueprint("api", __name__, url_prefix="/api")


@bp.route("/progress-summary")
@login_required
def progress_summary():
    missions = mission_service.get_missions_with_progress(g.user.id)
    return jsonify({
        "labels": [f"M{m['id']}" for m in missions],
        "accuracy": [m["accuracy"] for m in missions],
        "stars": [m["stars"] for m in missions],
        "status": [m["status"] for m in missions],
    })
