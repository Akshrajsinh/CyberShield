"""Training Academy: a static knowledge hub covering every learning outcome
in the spec (section 3), independent of the story missions. Reuses the
chatbot's knowledge base so explanations stay consistent everywhere."""
from flask import Blueprint, render_template
from services import chatbot_service, mission_service
from utils.decorators import login_required

bp = Blueprint("learning", __name__, url_prefix="/academy")

# tag -> related mission id, so each topic card can deep-link to practice
TOPIC_MISSION_MAP = {
    "phishing": 1, "upi_scam": 2, "social_engineering": 3, "fake_website": 4,
    "otp_fraud": 5, "qr_scam": 6, "wifi_attack": 7, "ransomware": 8,
    "crypto_fraud": 9, "digital_forensics": 10, "cyber_laws": 11,
    "malware": 8, "password_security": None, "email_spoofing": 1,
}


@bp.route("/")
@login_required
def academy():
    data = chatbot_service.load_intents_data()
    skip = {"greeting", "thanks", "goodbye", "faq_missions", "faq_xp", "faq_certificate"}
    topics = []
    for intent in data["intents"]:
        if intent["tag"] in skip:
            continue
        topics.append({
            "tag": intent["tag"],
            "title": intent["tag"].replace("_", " ").title(),
            "summary": intent["responses"][0],
            "mission_id": TOPIC_MISSION_MAP.get(intent["tag"]),
        })
    return render_template("learning/cyber_awareness.html", topics=topics)
