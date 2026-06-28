import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from models import query_one, query_all
from models import user as user_model
from tests.test_auth import CyberShieldTestCase


class TestDatabase(CyberShieldTestCase):

    def test_demo_and_admin_accounts_seeded(self):
        with self.app.test_request_context():
            demo = user_model.get_by_username("demo")
            admin = user_model.get_by_username("admin")
        self.assertIsNotNone(demo)
        self.assertIsNotNone(admin)
        self.assertTrue(admin.is_admin_user)
        self.assertFalse(demo.is_admin_user)

    def test_all_expected_tables_exist(self):
        expected = {"users", "mission_progress", "quiz_attempts", "achievements",
                    "user_achievements", "certificates", "chat_logs", "audit_logs"}
        with self.app.test_request_context():
            rows = query_all("SELECT name FROM sqlite_master WHERE type='table'")
        names = {r["name"] for r in rows}
        self.assertTrue(expected.issubset(names), f"missing tables: {expected - names}")

    def test_password_is_hashed_not_plaintext(self):
        with self.app.test_request_context():
            user_model.create_user("hashcheck", "hash@example.com", "Hash Check", "supersecret123")
            row = query_one("SELECT password_hash FROM users WHERE username = ?", ("hashcheck",))
        self.assertNotEqual(row["password_hash"], "supersecret123")
        self.assertTrue(len(row["password_hash"]) > 20)

    def test_xp_increment_is_persisted(self):
        with self.app.test_request_context():
            u = user_model.create_user("xpcheck", "xp@example.com", "XP Check", "password123")
            new_total = user_model.add_xp(u.id, 50)
            reloaded = user_model.get_by_id(u.id)
        self.assertEqual(new_total, 50)
        self.assertEqual(reloaded.xp, 50)

    def test_rank_thresholds(self):
        self.assertEqual(user_model.rank_for_xp(0), "Trainee Investigator")
        self.assertEqual(user_model.rank_for_xp(200), "Junior Cyber Investigator")
        self.assertEqual(user_model.rank_for_xp(5000), "CyberShield Legend")


if __name__ == "__main__":
    unittest.main()
