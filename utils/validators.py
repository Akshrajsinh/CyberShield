import re

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,20}$")


def is_valid_email(email):
    return bool(email) and bool(EMAIL_RE.match(email.strip()))


def is_valid_username(username):
    return bool(username) and bool(USERNAME_RE.match(username.strip()))


def is_valid_password(password):
    return bool(password) and len(password) >= 6


def password_strength(password: str) -> dict:
    """Used by the standalone Password Strength Challenge in the Cyber Lab."""
    if not password:
        return {"score": 0, "label": "Empty", "tips": ["Enter a password to check."]}

    score = 0
    tips = []

    length = len(password)
    if length >= 12:
        score += 2
    elif length >= 8:
        score += 1
    else:
        tips.append("Use at least 8-12 characters.")

    has_lower = any(c.islower() for c in password)
    has_upper = any(c.isupper() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_symbol = any(not c.isalnum() for c in password)

    score += sum([has_lower, has_upper, has_digit, has_symbol])

    if not has_upper:
        tips.append("Add at least one UPPERCASE letter.")
    if not has_digit:
        tips.append("Add at least one number.")
    if not has_symbol:
        tips.append("Add a symbol like ! @ # $ %.")

    common_passwords = {"password", "123456", "qwerty", "admin", "letmein",
                         "password123", "iloveyou", "welcome", "abc123"}
    if password.lower() in common_passwords:
        score = 0
        tips = ["This is one of the most commonly leaked passwords in the world. Never use it."]

    if score >= 6:
        label = "Very Strong"
    elif score >= 4:
        label = "Strong"
    elif score >= 2:
        label = "Weak"
    else:
        label = "Very Weak"

    if not tips:
        tips.append("Great job! This password follows strong security practices.")

    return {"score": min(score, 6), "label": label, "tips": tips}
