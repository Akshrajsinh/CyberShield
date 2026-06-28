import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from tests.test_auth import CyberShieldTestCase


class TestChatbot(CyberShieldTestCase):

    def setUp(self):
        super().setUp()
        self.register(self.client, "chatuser")

    def test_chatbot_page_loads(self):
        r = self.client.get("/chatbot/")
        self.assertEqual(r.status_code, 200)

    def test_phishing_question_returns_phishing_intent(self):
        r = self.client.post("/chatbot/send", json={"message": "what is phishing?"})
        data = r.get_json()
        self.assertEqual(data["intent"], "phishing")
        self.assertIn("phishing", data["response"].lower())

    def test_otp_question_returns_otp_intent(self):
        r = self.client.post("/chatbot/send", json={"message": "should I share my otp with the bank?"})
        data = r.get_json()
        self.assertEqual(data["intent"], "otp_fraud")

    def test_gibberish_returns_fallback(self):
        r = self.client.post("/chatbot/send", json={"message": "asdkjqwepoiqwe zzz blah"})
        data = r.get_json()
        self.assertEqual(data["intent"], "fallback")

    def test_empty_message_rejected(self):
        r = self.client.post("/chatbot/send", json={"message": "   "})
        self.assertEqual(r.status_code, 400)

    def test_chat_history_persisted(self):
        self.client.post("/chatbot/send", json={"message": "tell me about ransomware"})
        r = self.client.get("/chatbot/")
        self.assertIn(b"ransomware", r.data.lower())


if __name__ == "__main__":
    unittest.main()
