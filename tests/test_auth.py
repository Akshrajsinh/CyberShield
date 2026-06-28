"""
Run with:  python -m pytest tests/   (or python -m unittest discover tests)

Uses Python's built-in unittest + Flask's test client -- no extra test
dependencies required beyond what's already in requirements.txt.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app


class CyberShieldTestCase(unittest.TestCase):
    """Shared setup: a fresh app + temporary sqlite DB per test."""

    def setUp(self):
        self.app = create_app("testing")
        self.client = self.app.test_client()
        self._db_path = self.app.config["DATABASE_PATH"]

    def tearDown(self):
        if os.path.exists(self._db_path):
            os.remove(self._db_path)

    def register(self, client, username, email=None, password="password123", full_name="Test User"):
        email = email or f"{username}@example.com"
        return client.post("/register", data={
            "full_name": full_name, "username": username, "email": email,
            "password": password, "confirm_password": password,
        }, follow_redirects=True)


class TestAuth(CyberShieldTestCase):

    def test_login_page_loads(self):
        r = self.client.get("/login")
        self.assertEqual(r.status_code, 200)

    def test_register_and_redirect_to_dashboard(self):
        r = self.register(self.client, "agentsmith")
        self.assertEqual(r.status_code, 200)
        dashboard = self.client.get("/dashboard")
        self.assertIn(b"Cases Closed", dashboard.data)

    def test_duplicate_username_rejected(self):
        self.register(self.client, "dupeuser")
        anon = self.app.test_client()
        r = self.register(anon, "dupeuser", email="other@example.com")
        self.assertIn(b"already taken", r.data)

    def test_password_mismatch_rejected(self):
        r = self.client.post("/register", data={
            "full_name": "Mismatch", "username": "mismatchuser", "email": "m@example.com",
            "password": "password123", "confirm_password": "different456",
        }, follow_redirects=True)
        self.assertIn(b"do not match", r.data)

    def test_demo_account_seeded_and_logs_in(self):
        r = self.client.post("/login", data={"identifier": "demo", "password": "demo1234"},
                              follow_redirects=True)
        self.assertEqual(r.status_code, 200)

    def test_wrong_password_rejected(self):
        r = self.client.post("/login", data={"identifier": "demo", "password": "wrong"},
                              follow_redirects=True)
        self.assertIn(b"Invalid username", r.data)

    def test_logout_clears_session(self):
        self.register(self.client, "logoutuser")
        self.client.get("/logout")
        r = self.client.get("/dashboard", follow_redirects=True)
        # after logout, dashboard should bounce to login (guest view shows the login form)
        self.assertIn(b"Enter Investigation Center", r.data)

    def test_dashboard_requires_login(self):
        anon = self.app.test_client()
        r = anon.get("/dashboard", follow_redirects=True)
        self.assertIn(b"Enter Investigation Center", r.data)


if __name__ == "__main__":
    unittest.main()
