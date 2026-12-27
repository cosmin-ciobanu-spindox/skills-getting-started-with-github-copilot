import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.activities = {
            "Chess Club": {
                "description": "Chess",
                "schedule": "Friday",
                "max_participants": 5,
                "participants": ["student@example.com", "other@example.com"],
            }
        }
        self.patcher = patch.dict(activities, self.activities, clear=True)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_unregister_removes_only_the_selected_participant(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "student@example.com"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self.client.get("/activities").json()["Chess Club"]["participants"],
            ["other@example.com"],
        )

    def test_unregister_removes_duplicate_entries(self):
        self.activities["Chess Club"]["participants"].append("student@example.com")

        response = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "student@example.com"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self.client.get("/activities").json()["Chess Club"]["participants"],
            ["other@example.com"],
        )

    def test_student_can_sign_up_again_after_unregistering(self):
        params = {"email": "student@example.com"}
        unregister = self.client.delete("/activities/Chess%20Club/signup", params=params)
        self.assertEqual(unregister.status_code, 200)

        response = self.client.post("/activities/Chess%20Club/signup", params=params)

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "student@example.com",
            self.client.get("/activities").json()["Chess Club"]["participants"],
        )

    def test_unknown_activity_returns_not_found(self):
        response = self.client.delete(
            "/activities/Unknown/signup", params={"email": "student@example.com"}
        )
        self.assertEqual(response.status_code, 404)

    def test_unknown_participant_returns_not_found_without_changes(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "missing@example.com"}
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            self.client.get("/activities").json()["Chess Club"]["participants"],
            ["student@example.com", "other@example.com"],
        )


if __name__ == "__main__":
    unittest.main()
