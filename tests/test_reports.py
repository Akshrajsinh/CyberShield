import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from services import mission_service
from tests.test_auth import CyberShieldTestCase


class TestCertificates(CyberShieldTestCase):

    def setUp(self):
        super().setUp()
        self.register(self.client, "certuser")

    def _complete_mission_1(self):
        self.client.get("/investigation/1/play")
        with self.app.app_context():
            raw = mission_service.get_mission_raw(1)
        evidence_clicks = {ev["id"]: [c["id"] for c in ev["clues"] if c["correct"]] for ev in raw["evidence"]}
        quiz_answers = [q["answer"] for q in raw["quiz"]]
        r = self.client.post("/investigation/1/submit", json={
            "evidence_clicks": evidence_clicks, "quiz_answers": quiz_answers,
        })
        return r.get_json()

    def test_certificate_pdf_is_downloadable_and_valid_pdf(self):
        result = self._complete_mission_1()
        cert_id = result["certificate_id"]
        self.assertIsNotNone(cert_id)
        r = self.client.get(f"/certificates/{cert_id}/download")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data[:4], b"%PDF")
        self.assertGreater(len(r.data), 500, "PDF should not be a near-empty/broken file")

    def test_certificate_list_page_shows_certificate(self):
        self._complete_mission_1()
        r = self.client.get("/certificates/")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Mission 1 Certificate", r.data)

    def test_cannot_download_another_users_certificate(self):
        result = self._complete_mission_1()
        cert_id = result["certificate_id"]

        other_client = self.app.test_client()
        self.register(other_client, "snooper")
        r = other_client.get(f"/certificates/{cert_id}/download")
        self.assertEqual(r.status_code, 404)


if __name__ == "__main__":
    unittest.main()
