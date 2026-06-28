"""Cyber Lab: standalone practice tools (outside the story missions),
matching spec sections 8 (mini games) and 13 (investigation tools)."""
import random
from flask import Blueprint, render_template, request, jsonify
from utils.validators import password_strength
from utils.security import sha256_hash, md5_hash
from utils.decorators import login_required

bp = Blueprint("lab", __name__, url_prefix="/lab")

# Simulated WHOIS dataset -- no real network lookups are made.
_WHOIS_DB = {
    "sbi-secure-verify.com": {"registered": "3 days ago", "registrar": "NameCheap (privacy-protected)",
                               "country": "Unknown (proxy)", "verdict": "Highly Suspicious"},
    "amaz0n-megasale.in": {"registered": "11 days ago", "registrar": "GoDaddy (privacy-protected)",
                            "country": "Unknown (proxy)", "verdict": "Highly Suspicious"},
    "onlinesbi.com": {"registered": "22 years ago", "registrar": "MarkMonitor Inc.",
                       "country": "India", "verdict": "Looks Legitimate"},
    "google.com": {"registered": "27 years ago", "registrar": "MarkMonitor Inc.",
                    "country": "United States", "verdict": "Looks Legitimate"},
    "flipkart.com": {"registered": "18 years ago", "registrar": "MarkMonitor Inc.",
                      "country": "India", "verdict": "Looks Legitimate"},
}


@bp.route("/")
@login_required
def home():
    return render_template("lab/cyber_lab.html")


@bp.route("/password-checker", methods=["POST"])
@login_required
def password_checker():
    pw = (request.get_json(silent=True) or {}).get("password", "")
    return jsonify(password_strength(pw))


@bp.route("/hash-generator", methods=["POST"])
@login_required
def hash_generator():
    text = (request.get_json(silent=True) or {}).get("text", "")
    return jsonify({"sha256": sha256_hash(text), "md5": md5_hash(text)})


@bp.route("/whois-lookup", methods=["POST"])
@login_required
def whois_lookup():
    domain = (request.get_json(silent=True) or {}).get("domain", "").strip().lower()
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    if domain in _WHOIS_DB:
        return jsonify({"domain": domain, "found": True, **_WHOIS_DB[domain]})

    # Unknown domain -> generate a plausible but clearly SIMULATED result
    suspicious_hint = any(s in domain for s in ["secure", "verify", "login", "0", "-update", "offer"])
    fake_days = random.randint(2, 40) if suspicious_hint else random.randint(800, 7000)
    return jsonify({
        "domain": domain or "(empty)",
        "found": False,
        "registered": f"{fake_days} days ago (simulated)",
        "registrar": "Unknown Registrar (simulated)",
        "country": "Unknown",
        "verdict": "Highly Suspicious" if suspicious_hint or fake_days < 90 else "Use Caution -- verify independently",
    })
