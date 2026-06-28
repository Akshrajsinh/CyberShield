from flask import Blueprint, render_template, g
from models import achievement as achievement_model
from utils.decorators import login_required

bp = Blueprint("achievements", __name__, url_prefix="/achievements")


@bp.route("/")
@login_required
def view():
    all_achievements = achievement_model.all_achievements()
    earned_codes = achievement_model.earned_codes(g.user.id)
    return render_template(
        "achievements/achievements.html",
        all_achievements=all_achievements,
        earned_codes=earned_codes,
    )
