from flask import Blueprint, render_template, g
from models import user as user_model
from utils.decorators import login_required

bp = Blueprint("leaderboard", __name__, url_prefix="/leaderboard")


@bp.route("/")
@login_required
def view():
    top_users = user_model.leaderboard(limit=50)
    my_rank = None
    for i, u in enumerate(top_users, start=1):
        if u.id == g.user.id:
            my_rank = i
            break
    return render_template("leaderboard/leaderboard.html", top_users=top_users, my_rank=my_rank)
