from flask import Blueprint, render_template, g, request, jsonify
from services import chatbot_service
from models import conversation as conversation_model
from utils.decorators import login_required

bp = Blueprint("chatbot", __name__, url_prefix="/chatbot")


@bp.route("/")
@login_required
def view():
    history = conversation_model.history_for_user(g.user.id)
    topics = chatbot_service.suggested_topics()
    return render_template("chatbot/chatbot.html", history=history, topics=topics)


@bp.route("/send", methods=["POST"])
@login_required
def send():
    message = (request.get_json(silent=True) or {}).get("message", "").strip()
    if not message:
        return jsonify({"error": "Empty message"}), 400
    response, intent = chatbot_service.get_response(message)
    conversation_model.log_message(g.user.id, message, response, intent)
    return jsonify({"response": response, "intent": intent})
