import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration shared by all environments."""
    BASE_DIR = BASE_DIR
    SECRET_KEY = os.environ.get("SECRET_KEY", "cybershield-dev-secret-key-change-in-production")
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)

    DATABASE_PATH = os.environ.get(
        "DATABASE_PATH", os.path.join(BASE_DIR, "instance", "cybershield.db")
    )

    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
    CERTIFICATE_FOLDER = os.path.join(BASE_DIR, "certificates", "generated")
    MISSION_DATA_FOLDER = os.path.join(BASE_DIR, "mission_data")
    CHATBOT_DATA_FOLDER = os.path.join(BASE_DIR, "chatbot")
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB upload cap

    # XP / Game balance constants (spec section 12: XP SYSTEM)
    XP_EVIDENCE_FOUND = 20
    XP_CORRECT_ANSWER = 10
    XP_FAST_BONUS = 15
    XP_PERFECT_BONUS = 50
    FAST_INVESTIGATION_SECONDS = 180  # used by the "Speed Demon" achievement


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


class TestingConfig(Config):
    TESTING = True
    DATABASE_PATH = os.path.join(BASE_DIR, "instance", "test_cybershield.db")
    WTF_CSRF_ENABLED = False


config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig,
}
