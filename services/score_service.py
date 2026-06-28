"""
The grading engine. Takes the raw payload sent by static/js/missions.js when
a player finishes a mission (which clue-spans they clicked + their quiz
answers + how long they took) and turns it into a score, XP, stars,
unlocked achievements, and a certificate -- all validated server-side
against the *raw* (unrendered) mission JSON so a player can't simply send
arbitrary scores from the browser console.
"""
from flask import current_app
from models import mission as mission_model
from models import quiz as quiz_model
from models import user as user_model
from models import achievement as achievement_model
from models import certificate as certificate_model
from services import mission_service, certificate_service
from utils.constants import stars_for_accuracy


def grade_evidence(mission_raw, evidence_clicks):
    """evidence_clicks: { evidence_id: [clue_id, ...] } as sent by the client.
    Returns (evidence_results, score, max_score, evidence_found_count)."""
    evidence_results = []
    score = 0
    max_score = 0
    evidence_found_count = 0

    for ev in mission_raw["evidence"]:
        eid = ev["id"]
        clicked = set(evidence_clicks.get(eid, []))
        clue_breakdown = []
        ev_points = 0
        ev_max = 0
        found_any_true_clue = False

        for clue in ev["clues"]:
            is_correct_clue = bool(clue.get("correct"))
            was_clicked = clue["id"] in clicked
            if is_correct_clue:
                ev_max += clue["points"]
            status = "missed"
            if is_correct_clue and was_clicked:
                status = "found"
                ev_points += clue["points"]
                found_any_true_clue = True
            elif is_correct_clue and not was_clicked:
                status = "missed"
            elif (not is_correct_clue) and was_clicked:
                status = "false_positive"
            else:
                status = "correctly_ignored"

            clue_breakdown.append({
                "id": clue["id"],
                "correct": is_correct_clue,
                "clicked": was_clicked,
                "status": status,
                "points": clue["points"] if is_correct_clue else 0,
                "explanation": clue.get("explanation", ""),
            })

        if found_any_true_clue:
            evidence_found_count += 1

        score += ev_points
        max_score += ev_max
        evidence_results.append({
            "id": eid,
            "label": ev.get("label", eid),
            "points_earned": ev_points,
            "points_possible": ev_max,
            "clues": clue_breakdown,
            "fully_solved": ev_points == ev_max and ev_max > 0,
        })

    return evidence_results, score, max_score, evidence_found_count


def grade_quiz(mission_raw, quiz_answers):
    """quiz_answers: list[int] selected option index per question (same order
    as mission_raw['quiz']). Returns (quiz_results, correct_count)."""
    quiz_results = []
    correct_count = 0
    questions = mission_raw["quiz"]

    for i, q in enumerate(questions):
        selected = quiz_answers[i] if i < len(quiz_answers) else -1
        is_correct = selected == q["answer"]
        if is_correct:
            correct_count += 1
        quiz_results.append({
            "question": q["q"],
            "selected": selected,
            "correct_option": q["answer"],
            "is_correct": is_correct,
            "explanation": q.get("explain", ""),
            "options": q["options"],
        })
    return quiz_results, correct_count


def submit_mission(user, mission_id, evidence_clicks, quiz_answers, time_taken_seconds):
    mission_raw = mission_service.get_mission_raw(mission_id)
    if not mission_raw:
        return None

    cfg = current_app.config
    evidence_results, clue_score, max_clue_score, evidence_found = grade_evidence(
        mission_raw, evidence_clicks)
    quiz_results, quiz_correct = grade_quiz(mission_raw, quiz_answers)

    evidence_total = len(mission_raw["evidence"])
    quiz_total = len(mission_raw["quiz"])

    clue_accuracy = (clue_score / max_clue_score * 100) if max_clue_score else 100.0
    quiz_accuracy = (quiz_correct / quiz_total * 100) if quiz_total else 100.0
    overall_accuracy = round((clue_accuracy * 0.6) + (quiz_accuracy * 0.4), 1)

    # ---- XP (section 12 of the design spec) ----
    xp = 0
    xp += evidence_found * cfg["XP_EVIDENCE_FOUND"]
    xp += quiz_correct * cfg["XP_CORRECT_ANSWER"]

    fast_threshold = max(60, evidence_total * 45 + quiz_total * 20)
    is_fast = 0 < time_taken_seconds <= fast_threshold
    if is_fast:
        xp += cfg["XP_FAST_BONUS"]

    is_perfect = overall_accuracy >= 99.5
    if is_perfect:
        xp += cfg["XP_PERFECT_BONUS"]

    stars = stars_for_accuracy(overall_accuracy)

    # ---- persist ----
    for i, qr in enumerate(quiz_results):
        quiz_model.record_attempt(user.id, mission_id, i, qr["selected"], qr["is_correct"])

    mission_model.complete_mission(
        user_id=user.id, mission_id=mission_id, score=clue_score, xp_earned=xp,
        accuracy=overall_accuracy, stars=stars, time_taken_seconds=time_taken_seconds,
        evidence_found=evidence_found, evidence_total=evidence_total,
    )
    new_total_xp = user_model.add_xp(user.id, xp)
    mission_service.unlock_next_mission(user.id, mission_id)

    newly_awarded = check_achievements(user.id)

    certificate = None
    if overall_accuracy >= 50:
        certificate = certificate_service.generate_mission_certificate(user, mission_raw, overall_accuracy, stars)
        if certificate:
            cert_badge = achievement_model.award(user.id, "first_certificate")
            if cert_badge:
                newly_awarded.append(cert_badge)

    master_certificate = None
    if mission_service.total_mission_count() and \
            user_model.completed_missions_count(user.id) >= mission_service.total_mission_count():
        master_certificate = certificate_service.generate_master_certificate(user)

    return {
        "mission_id": mission_id,
        "mission_title": mission_raw["title"],
        "evidence_results": evidence_results,
        "quiz_results": quiz_results,
        "clue_score": clue_score,
        "max_clue_score": max_clue_score,
        "evidence_found": evidence_found,
        "evidence_total": evidence_total,
        "quiz_correct": quiz_correct,
        "quiz_total": quiz_total,
        "overall_accuracy": overall_accuracy,
        "stars": stars,
        "xp_earned": xp,
        "new_total_xp": new_total_xp,
        "is_fast": is_fast,
        "is_perfect": is_perfect,
        "new_rank": user_model.rank_for_xp(new_total_xp),
        "newly_awarded_achievements": [dict(a) for a in newly_awarded if a],
        "certificate_id": certificate["id"] if certificate else None,
        "master_certificate_id": master_certificate["id"] if master_certificate else None,
        "learning": mission_raw.get("learning", {}),
        "suspect": mission_raw.get("suspect", {}),
    }


def check_achievements(user_id):
    """Compares the user's current stats against the achievement catalogue
    and awards any newly-earned badges. Returns list of newly awarded rows."""
    awarded = []
    completed = user_model.completed_missions_count(user_id)
    perfect = mission_model.perfect_mission_count(user_id)
    fast = mission_model.fast_mission_count(
        user_id, current_app.config["FAST_INVESTIGATION_SECONDS"])
    quiz_correct_total = quiz_model.correct_count_for_user(user_id)
    user = user_model.get_by_id(user_id)
    total_missions = mission_service.total_mission_count()

    for ach in achievement_model.all_achievements():
        code = ach["code"]
        ctype = ach["condition_type"]
        cval = ach["condition_value"]
        earned = False

        if ctype == "missions_completed" and completed >= cval:
            earned = True
        elif ctype == "all_missions" and completed >= total_missions:
            earned = True
        elif ctype == "perfect_missions" and perfect >= cval:
            earned = True
        elif ctype == "fast_missions" and fast >= cval:
            earned = True
        elif ctype == "quiz_correct_total" and quiz_correct_total >= cval:
            earned = True
        elif ctype == "xp_total" and user and user.xp >= cval:
            earned = True
        elif ctype == "category_phishing" and completed >= 13:
            earned = True
        elif ctype == "category_crypto" and completed >= 9:
            earned = True

        if earned:
            result = achievement_model.award(user_id, code)
            if result:
                awarded.append(result)

    return awarded
