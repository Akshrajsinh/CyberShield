"""
Convenience launcher: `python run.py`

(You can also use `flask --app app run --debug` if you prefer the Flask CLI.)
"""
import os
from app import create_app

if __name__ == "__main__":
    app = create_app(os.environ.get("FLASK_ENV", "development"))
    port = int(os.environ.get("PORT", 5000))
    print("=" * 60)
    print("  CyberShield: Interactive Cyber Crime Investigation Simulator")
    print(f"  Running at: http://127.0.0.1:{port}")
    print("=" * 60)
    app.run(host="0.0.0.0", port=port, debug=app.config.get("DEBUG", True))
