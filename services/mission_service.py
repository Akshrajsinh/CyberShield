"""
Loads static mission content from mission_data/*.json and prepares it for
rendering -- in particular, turning the small `[[clue_id::displayed text]]`
markup used inside evidence text into safe, clickable <span> elements for
the investigation mini-game (see static/js/missions.js).

Mission *content* is static (lives in JSON files). Player *progress* lives
in the database (models/mission.py). This module deliberately knows
nothing about the database.
"""
import json
import os
import re
from functools import lru_cache
from markupsafe import Markup, escape

from flask import current_app
from models import mission as mission_progress_model

CLUE_PATTERN = re.compile(r"\[\[(?P<id>[a-zA-Z0-9_]+)::(?P<text>.*?)\]\]", re.DOTALL)


def _render_clue_field(raw_text, evidence_id):
    """Escape arbitrary text then turn [[id::text]] markup into clickable spans."""
    if raw_text is None:
        return ""
    escaped = str(escape(str(raw_text)))

    def _sub(m):
        clue_id = m.group("id")
        text = m.group("text")
        return (f'<span class="clue-span" data-clue="{clue_id}" '
                f'data-evidence="{evidence_id}" tabindex="0" role="button">{text}</span>')

    rendered = CLUE_PATTERN.sub(_sub, escaped)
    rendered = rendered.replace("\n", "<br>")
    return Markup(rendered)


def _render_evidence(evidence_item):
    """Return a copy of the evidence dict with all text fields rendered to safe HTML
    and a flat list of clue metadata (id, correct, points, explanation)."""
    item = dict(evidence_item)
    eid = item["id"]
    fields = item.get("fields", {})
    rendered_fields = {}
    for key, value in fields.items():
        if isinstance(value, list):
            rendered_fields[key] = [_render_clue_field(v, eid) for v in value]
        else:
            rendered_fields[key] = _render_clue_field(value, eid)
    item["fields"] = rendered_fields
    item["clue_count"] = len([c for c in item.get("clues", []) if c.get("correct")])
    return item


def mission_data_dir():
    return current_app.config["MISSION_DATA_FOLDER"]


@lru_cache(maxsize=1)
def _load_all_raw():
    """Loads + caches the raw JSON of every mission file, sorted by id.
    Cached for the process lifetime since mission content never changes
    at runtime (editing the JSON files requires an app restart, same as
    editing any other source file)."""
    folder = os.environ.get("CYBERSHIELD_MISSION_DIR") or _MISSION_DIR_FALLBACK[0]
    missions = []
    for filename in sorted(os.listdir(folder)):
        if filename.endswith(".json"):
            with open(os.path.join(folder, filename), "r", encoding="utf-8") as f:
                missions.append(json.load(f))
    missions.sort(key=lambda m: m["id"])
    return missions


_MISSION_DIR_FALLBACK = [None]


def configure(app):
    """Called once from app.py so the (cache-friendly) loader knows the path
    without needing an app/request context every time it's called."""
    _MISSION_DIR_FALLBACK[0] = app.config["MISSION_DATA_FOLDER"]


def get_all_mission_summaries():
    """Lightweight list (no evidence rendering) for the mission list page."""
    summaries = []
    for m in _load_all_raw():
        summaries.append({
            "id": m["id"],
            "title": m["title"],
            "category": m["category"],
            "difficulty": m["difficulty"],
            "briefing_short": m["briefing"][:140] + ("..." if len(m["briefing"]) > 140 else ""),
            "evidence_count": len(m["evidence"]),
            "quiz_count": len(m["quiz"]),
            "max_score": sum(c["points"] for e in m["evidence"] for c in e["clues"] if c.get("correct")),
        })
    return summaries


def get_mission(mission_id):
    """Full mission dict with evidence text rendered to safe clickable HTML."""
    for m in _load_all_raw():
        if m["id"] == mission_id:
            rendered = dict(m)
            rendered["evidence"] = [_render_evidence(e) for e in m["evidence"]]
            return rendered
    return None


def get_mission_raw(mission_id):
    """Unrendered mission dict -- used server-side for scoring (answer keys)."""
    for m in _load_all_raw():
        if m["id"] == mission_id:
            return m
    return None


def total_mission_count():
    return len(_load_all_raw())


def get_missions_with_progress(user_id):
    """Merge static mission summaries with this user's DB progress + lock state.
    Mission 1 is always unlocked; mission N unlocks once mission N-1 is completed."""
    progress_map = mission_progress_model.get_all_progress(user_id)
    summaries = get_all_mission_summaries()
    results = []
    previous_completed = True  # mission 1 always unlocked
    for s in summaries:
        progress = progress_map.get(s["id"])
        if progress and progress["status"] == "completed":
            status = "completed"
        elif previous_completed:
            status = "unlocked"
        else:
            status = "locked"
        merged = dict(s)
        merged["status"] = status
        merged["score"] = progress["score"] if progress else 0
        merged["stars"] = progress["stars"] if progress else 0
        merged["accuracy"] = progress["accuracy"] if progress else 0
        merged["attempts"] = progress["attempts"] if progress else 0
        results.append(merged)
        previous_completed = status == "completed"
    return results


def unlock_next_mission(user_id, completed_mission_id):
    next_id = completed_mission_id + 1
    if next_id <= total_mission_count():
        mission_progress_model.unlock_mission(user_id, next_id)
