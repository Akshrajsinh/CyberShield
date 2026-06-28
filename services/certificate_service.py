"""
Generates downloadable PDF certificates using reportlab (no external image
assets required -- everything is drawn with vector shapes + text so it
works the same on every machine).
"""
import os
from datetime import datetime

from flask import current_app
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas

from models import certificate as certificate_model

NAVY = HexColor("#0b1220")
CYAN = HexColor("#22d3ee")
GOLD = HexColor("#fbbf24")
SLATE = HexColor("#94a3b8")
WHITE = HexColor("#f8fafc")


def _draw_border(c, width, height):
    c.setStrokeColor(CYAN)
    c.setLineWidth(3)
    c.rect(1 * cm, 1 * cm, width - 2 * cm, height - 2 * cm)
    c.setStrokeColor(GOLD)
    c.setLineWidth(1)
    c.rect(1.4 * cm, 1.4 * cm, width - 2.8 * cm, height - 2.8 * cm)


def _draw_background(c, width, height):
    c.setFillColor(NAVY)
    c.rect(0, 0, width, height, stroke=0, fill=1)
    # subtle "circuit" corner accents
    c.setStrokeColor(CYAN)
    c.setLineWidth(1)
    for offset in range(0, 4):
        c.line(0.6 * cm + offset * 0.35 * cm, height - 0.6 * cm,
               0.6 * cm + offset * 0.35 * cm, height - 0.6 * cm - 1.2 * cm)


def _certificate_canvas(file_path, title_lines, recipient_name, body_lines, serial_number, footer_lines):
    width, height = landscape(A4)
    c = canvas.Canvas(file_path, pagesize=landscape(A4))

    _draw_background(c, width, height)
    _draw_border(c, width, height)

    c.setFillColor(CYAN)
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(width / 2, height - 2.6 * cm, "🛡  C Y B E R S H I E L D")

    c.setFillColor(WHITE)
    c.setFont("Helvetica-Bold", 30)
    y = height - 4.2 * cm
    for line in title_lines:
        c.drawCentredString(width / 2, y, line)
        y -= 1.0 * cm

    c.setFillColor(SLATE)
    c.setFont("Helvetica", 13)
    c.drawCentredString(width / 2, y - 0.4 * cm, "This certificate is proudly presented to")
    y -= 1.6 * cm

    c.setFillColor(GOLD)
    c.setFont("Helvetica-Bold", 26)
    c.drawCentredString(width / 2, y, recipient_name)
    y -= 0.6 * cm
    c.setStrokeColor(GOLD)
    c.setLineWidth(1)
    c.line(width / 2 - 5 * cm, y, width / 2 + 5 * cm, y)
    y -= 1.0 * cm

    c.setFillColor(WHITE)
    c.setFont("Helvetica", 12)
    for line in body_lines:
        c.drawCentredString(width / 2, y, line)
        y -= 0.62 * cm

    # footer: date + serial number + signature line
    c.setFillColor(SLATE)
    c.setFont("Helvetica", 10)
    c.drawString(2.2 * cm, 2.1 * cm, f"Issued: {datetime.utcnow().strftime('%d %B %Y')}")
    c.drawString(2.2 * cm, 1.6 * cm, f"Certificate ID: {serial_number}")

    c.setFont("Helvetica-Oblique", 11)
    c.setFillColor(CYAN)
    c.drawRightString(width - 2.2 * cm, 2.1 * cm, "National Cyber Investigation Center")
    c.setFillColor(SLATE)
    c.setFont("Helvetica", 9)
    fy = 1.6 * cm
    for line in footer_lines:
        c.drawRightString(width - 2.2 * cm, fy, line)
        fy -= 0.4 * cm

    c.showPage()
    c.save()


def generate_mission_certificate(user, mission_raw, accuracy, stars):
    """One certificate per (user, mission). Re-generates the file if the
    mission is replayed with a new score, but reuses the DB row/serial."""
    folder = current_app.config["CERTIFICATE_FOLDER"]
    os.makedirs(folder, exist_ok=True)

    existing = certificate_model.get_for_user_mission(user.id, mission_raw["id"])
    filename = f"certificate_{user.id}_mission{mission_raw['id']}.pdf"
    file_path = os.path.join(folder, filename)

    _certificate_canvas(
        file_path,
        title_lines=["CASE CLOSED", f"Mission {mission_raw['id']}: {mission_raw['title']}"],
        recipient_name=user.full_name,
        body_lines=[
            f"for successfully investigating and resolving a case of {mission_raw['category']},",
            f"achieving {accuracy}% investigation accuracy and earning {stars} star(s).",
            "Awarded for demonstrating real-world cyber crime investigation skills.",
        ],
        serial_number=existing["serial_number"] if existing else "PENDING",
        footer_lines=["CyberShield Investigation Simulator"],
    )

    if existing:
        return existing
    return certificate_model.create_certificate(
        user.id, file_path, mission_id=mission_raw["id"], certificate_type="mission")


def generate_master_certificate(user):
    folder = current_app.config["CERTIFICATE_FOLDER"]
    os.makedirs(folder, exist_ok=True)

    existing = certificate_model.get_master_certificate(user.id)
    filename = f"certificate_{user.id}_master.pdf"
    file_path = os.path.join(folder, filename)

    _certificate_canvas(
        file_path,
        title_lines=["CYBER INVESTIGATION CERTIFICATE"],
        recipient_name=user.full_name,
        body_lines=[
            "for successfully completing all 15 missions of the CyberShield",
            "Interactive Cyber Crime Investigation Simulator,",
            f"reaching the rank of {user.rank} with {user.xp} XP.",
            "This recognises a strong, demonstrated understanding of phishing, malware,",
            "OTP/UPI/QR fraud, ransomware, crypto scams, and safe online behaviour.",
        ],
        serial_number=existing["serial_number"] if existing else "PENDING",
        footer_lines=["CyberShield Investigation Simulator", "Final Mastery Award"],
    )

    if existing:
        return existing
    return certificate_model.create_certificate(
        user.id, file_path, mission_id=None, certificate_type="master")
