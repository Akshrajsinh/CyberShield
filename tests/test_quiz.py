import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from services import mission_service, score_service
from models import achievement as achievement_model
from tests.test_auth import CyberShieldTestCase


class TestQuiz(CyberShieldTestCase):

    def setUp(self):
        super().setUp()
        self.register(self.client, "quizzer")

    def test_quiz_grading_counts_correct_answers(self):
        with self.app.app_context():
            raw = mission_service.get_mission_raw(1)
        # answer Q0 correctly, everything else wrong
        answers = [raw["quiz"][0]["answer"]] + [
            (q["answer"] + 1) % len(q["options"]) for q in raw["quiz"][1:]
        ]
        results, correct = score_service.grade_quiz(raw, answers)
        self.assertEqual(correct, 1)
        self.assertTrue(results[0]["is_correct"])
        self.assertFalse(results[1]["is_correct"])

    def test_missing_answers_treated_as_incorrect_not_crash(self):
        with self.app.app_context():
            raw = mission_service.get_mission_raw(1)
        results, correct = score_service.grade_quiz(raw, [])  # no answers submitted at all
        self.assertEqual(correct, 0)
        self.assertEqual(len(results), len(raw["quiz"]))

    def test_first_case_achievement_awarded_after_one_mission(self):
        self.client.get("/investigation/1/play")
        with self.app.app_context():
            raw = mission_service.get_mission_raw(1)
        evidence_clicks = {ev["id"]: [c["id"] for c in ev["clues"] if c["correct"]] for ev in raw["evidence"]}
        quiz_answers = [q["answer"] for q in raw["quiz"]]
        r = self.client.post("/investigation/1/submit", json={
            "evidence_clicks": evidence_clicks, "quiz_answers": quiz_answers,
        })
        result = r.get_json()
        codes = [a["code"] for a in result["newly_awarded_achievements"]]
        self.assertIn("first_case", codes)
        self.assertIn("perfect_score", codes)

    def test_achievement_catalogue_seeded(self):
        with self.app.app_context():
            all_ach = achievement_model.all_achievements()
        self.assertGreaterEqual(len(all_ach), 10)


if __name__ == "__main__":
    unittest.main()
