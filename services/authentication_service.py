"""Lightweight session-based authentication (no Flask-Login dependency).

Stores only the user's integer id in the Flask session cookie. The actual
User object is loaded once per request in app.py's before_request hook and
cached on flask.g.user.
"""
from flask import session, g
from models import user as user_model
from utils.validators import is_valid_email, is_valid_username, is_valid_password


def register_user(username, email, full_name, password, confirm_password):
    errors = []
    if not is_valid_username(username):
        errors.append("Username must be 3-20 characters (letters, numbers, underscore only).")
    if not is_valid_email(email):
        errors.append("Please enter a valid email address.")
    if not full_name or len(full_name.strip()) < 2:
        errors.append("Please enter your full name.")
    if not is_valid_password(password):
        errors.append("Password must be at least 6 characters.")
    if password != confirm_password:
        errors.append("Passwords do not match.")
    if not errors and user_model.get_by_username(username):
        errors.append("That username is already taken.")
    if not errors and user_model.get_by_email(email):
        errors.append("An account with that email already exists.")

    if errors:
        return None, errors

    new_user = user_model.create_user(username.strip(), email.strip().lower(), full_name.strip(), password)
    return new_user, []


def authenticate(identifier, password):
    identifier = (identifier or "").strip()
    user = user_model.get_by_username(identifier) or user_model.get_by_email(identifier.lower())
    if user and user_model.verify_password(user, password):
        return user
    return None


def login_session(user):
    session.clear()
    session["user_id"] = user.id
    session.permanent = True
    g.user = user
    user_model.update_last_login(user.id)


def logout_session():
    session.clear()
    g.user = None


def load_logged_in_user():
    """Called from app.py's before_request."""
    user_id = session.get("user_id")
    g.user = user_model.get_by_id(user_id) if user_id else None
    return g.user
