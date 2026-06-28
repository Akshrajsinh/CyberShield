"""
Cyber Buddy -- a small, fully offline rule-based chatbot. No external LLM
API is used (and none is required): the bot scores the user's message
against keyword patterns for each intent in chatbot/intents.json and
returns the best-matching canned response. This is intentionally simple
and transparent, in keeping with the spec's "chatbot" + "knowledge_base"
modules being a teaching tool, not a general-purpose AI.
"""
import json
import os
import random
import re
from functools import lru_cache

_INTENTS_PATH = [None]


def configure(app):
    _INTENTS_PATH[0] = os.path.join(app.config["CHATBOT_DATA_FOLDER"], "intents.json")


@lru_cache(maxsize=1)
def _load_intents():
    with open(_INTENTS_PATH[0], "r", encoding="utf-8") as f:
        return json.load(f)


def load_intents_data():
    """Public accessor (used by routes/learning.py's Training Academy page)."""
    return _load_intents()


def _tokenize(text):
    return re.findall(r"[a-zA-Z0-9']+", text.lower())


def get_response(message):
    data = _load_intents()
    tokens = set(_tokenize(message))
    message_lower = message.lower()

    best_intent = None
    best_score = 0

    for intent in data["intents"]:
        score = 0
        for pattern in intent["patterns"]:
            pattern_lower = pattern.lower()
            if pattern_lower in message_lower:
                score += 2 * len(pattern_lower.split())  # reward longer/more specific phrase matches
            else:
                pattern_tokens = set(_tokenize(pattern))
                score += len(pattern_tokens & tokens)
        if score > best_score:
            best_score = score
            best_intent = intent

    if best_intent and best_score > 0:
        return random.choice(best_intent["responses"]), best_intent["tag"]

    return random.choice(data["fallback_responses"]), "fallback"


def suggested_topics():
    data = _load_intents()
    # surface the "teaching" topics, not greeting/thanks/goodbye/faq
    skip = {"greeting", "thanks", "goodbye"}
    return [i["tag"].replace("_", " ").title() for i in data["intents"] if i["tag"] not in skip]
