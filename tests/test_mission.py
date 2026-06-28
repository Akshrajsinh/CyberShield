import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from services import mission_service
from tests.test_auth import CyberShieldTestCase


class TestMissions(CyberShieldTestCase):

    def setUp(self):
        super().setUp()
        self.register(self.client, "investigator1")

    def _raw(self, mission_id):
        with self.app.app_context():
            return mission_service.get_mission_raw(mission_id)

    def test_mission_list_loads(self):
        r = self.client.get("/missions/")
        self.assertEqual(r.status_code, 200)

    def test_total_mission_count_is_15(self):
        with self.app.app_context():
            self.assertEqual(mission_service.total_mission_count(), 15)

    def test_mission_1_unlocked_by_default(self):
        r = self.client.get("/missions/1")
        self.assertEqual(r.status_code, 200)
        self.assertNotIn(b"still locked", r.data)

    def test_mission_5_locked_for_new_user(self):
        r = self.client.get("/missions/5", follow_redirects=True)
        self.assertIn(b"still locked", r.data)

    def test_play_page_embeds_mission_json(self):
        r = self.client.get("/investigation/1/play")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'id="mission-data"', r.data)

    def test_perfect_submission_scores_100_and_grants_certificate(self):
        self.client.get("/investigation/1/play")
        raw = self._raw(1)
        evidence_clicks = {ev["id"]: [c["id"] for c in ev["clues"] if c["correct"]] for ev in raw["evidence"]}
        quiz_answers = [q["answer"] for q in raw["quiz"]]
        r = self.client.post("/investigation/1/submit", json={
            "evidence_clicks": evidence_clicks, "quiz_answers": quiz_answers,
        })
        result = r.get_json()
        self.assertEqual(result["overall_accuracy"], 100.0)
        self.assertEqual(result["stars"], 3)
        self.assertIsNotNone(result["certificate_id"])
        self.assertGreater(result["xp_earned"], 0)

    def test_zero_effort_submission_scores_0_no_certificate(self):
        self.client.get("/investigation/1/play")
        raw = self._raw(1)
        evidence_clicks = {ev["id"]: [] for ev in raw["evidence"]}
        wrong_answers = [(q["answer"] + 1) % len(q["options"]) for q in raw["quiz"]]
        r = self.client.post("/investigation/1/submit", json={
            "evidence_clicks": evidence_clicks, "quiz_answers": wrong_answers,
        })
        result = r.get_json()
        self.assertEqual(result["overall_accuracy"], 0.0)
        self.assertEqual(result["stars"], 0)
        self.assertIsNone(result["certificate_id"])

    def test_completing_mission_1_unlocks_mission_2(self):
        self.client.get("/investigation/1/play")
        raw = self._raw(1)
        evidence_clicks = {ev["id"]: [c["id"] for c in ev["clues"] if c["correct"]] for ev in raw["evidence"]}
        quiz_answers = [q["answer"] for q in raw["quiz"]]
        self.client.post("/investigation/1/submit", json={
            "evidence_clicks": evidence_clicks, "quiz_answers": quiz_answers,
        })
        r = self.client.get("/missions/2")
        self.assertEqual(r.status_code, 200)
        self.assertNotIn(b"still locked", r.data)

    def test_false_positive_click_does_not_award_points(self):
        """Clicking a decoy (correct=False) clue should not contribute score."""
        from services import score_service
        raw = self._raw(5)  # mission 5 (OTP Scam) contains a decoy clue by design
        decoy_ids = [c["id"] for ev in raw["evidence"] for c in ev["clues"] if not c["correct"]]
        self.assertTrue(decoy_ids, "expected mission 5 to contain at least one decoy clue")
        evidence_clicks = {ev["id"]: [c["id"] for c in ev["clues"] if not c["correct"]] for ev in raw["evidence"]}
        results, score, max_score, found = score_service.grade_evidence(raw, evidence_clicks)
        self.assertEqual(score, 0, "clicking only decoys should earn zero points")

    def test_all_15_missions_completable_in_sequence(self):
        with self.app.app_context():
            total = mission_service.total_mission_count()
        for mid in range(1, total + 1):
            r = self.client.get(f"/investigation/{mid}/play")
            self.assertEqual(r.status_code, 200, f"mission {mid} should be playable in sequence")
            raw = self._raw(mid)
            evidence_clicks = {ev["id"]: [c["id"] for c in ev["clues"] if c["correct"]] for ev in raw["evidence"]}
            quiz_answers = [q["answer"] for q in raw["quiz"]]
            r = self.client.post(f"/investigation/{mid}/submit", json={
                "evidence_clicks": evidence_clicks, "quiz_answers": quiz_answers,
            })
            self.assertEqual(r.status_code, 200)
        # after finishing mission 15, a master certificate should exist
        last_result = r.get_json()
        self.assertIsNotNone(last_result.get("master_certificate_id"))


if __name__ == "__main__":
    unittest.main()
