from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.db.database import init_db
from app.main import app


class ReminderTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "reminder_test.db"
        self.env = patch.dict(
            os.environ,
            {
                "CROPSENSE_DB_PATH": str(self.db_path),
                "AUTH_COOKIE_SECURE": "false",
                "AUTH_EXPOSE_RESET_URL": "false",
            },
        )
        self.env.start()
        init_db(self.db_path)
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.client.close()
        self.env.stop()
        self.temp_dir.cleanup()

    def signup(self, email: str = "farmer@example.com") -> None:
        response = self.client.post(
            "/api/auth/signup",
            json={
                "name": "Reminder Farmer",
                "email": email,
                "password": "Farmer123!",
                "agreedToTerms": True,
            },
        )
        self.assertEqual(response.status_code, 201, response.text)

    def create_reminder(self, **overrides) -> dict:
        payload = {
            "title": "Irrigate north field",
            "notes": "Check soil moisture first",
            "due_at": "2026-12-01T06:00:00+00:00",
        }
        payload.update(overrides)
        return self.client.post("/api/reminders", json=payload)

    def test_reminders_require_authentication(self) -> None:
        self.assertEqual(self.client.get("/api/reminders").status_code, 401)
        self.assertEqual(self.create_reminder().status_code, 401)

    def test_create_update_complete_and_delete_reminder(self) -> None:
        self.signup()
        created = self.create_reminder()
        self.assertEqual(created.status_code, 201, created.text)
        reminder = created.json()
        reminder_id = reminder["id"]
        self.assertFalse(reminder["completed"])
        self.assertIsNone(reminder["completed_at"])

        updated = self.client.patch(
            f"/api/reminders/{reminder_id}",
            json={"title": "Irrigate sugarcane plot", "due_at": "2026-12-02T05:30:00+05:30"},
        )
        self.assertEqual(updated.status_code, 200, updated.text)
        self.assertEqual(updated.json()["title"], "Irrigate sugarcane plot")
        self.assertEqual(updated.json()["due_at"], "2026-12-02T00:00:00Z")

        completed = self.client.patch(
            f"/api/reminders/{reminder_id}", json={"completed": True}
        )
        self.assertEqual(completed.status_code, 200, completed.text)
        self.assertTrue(completed.json()["completed"])
        self.assertIsNotNone(completed.json()["completed_at"])

        reopened = self.client.patch(
            f"/api/reminders/{reminder_id}", json={"completed": False}
        )
        self.assertEqual(reopened.status_code, 200, reopened.text)
        self.assertIsNone(reopened.json()["completed_at"])

        listed = self.client.get("/api/reminders")
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(len(listed.json()["reminders"]), 1)

        deleted = self.client.delete(f"/api/reminders/{reminder_id}")
        self.assertEqual(deleted.status_code, 204)
        self.assertEqual(self.client.get("/api/reminders").json()["reminders"], [])
        self.assertEqual(self.client.patch(f"/api/reminders/{reminder_id}", json={"completed": True}).status_code, 404)

    def test_validation_and_user_isolation(self) -> None:
        self.signup()
        self.assertEqual(self.create_reminder(title="   ").status_code, 422)
        self.assertEqual(self.create_reminder(due_at="2026-12-01T06:00:00").status_code, 422)
        own = self.create_reminder()
        self.assertEqual(own.status_code, 201, own.text)

        other = TestClient(app)
        try:
            signup = other.post(
                "/api/auth/signup",
                json={
                    "name": "Other Farmer",
                    "email": "other@example.com",
                    "password": "Farmer123!",
                    "agreedToTerms": True,
                },
            )
            self.assertEqual(signup.status_code, 201, signup.text)
            self.assertEqual(other.get("/api/reminders").json()["reminders"], [])
            self.assertEqual(other.patch(f"/api/reminders/{own.json()['id']}", json={"completed": True}).status_code, 404)
            self.assertEqual(other.delete(f"/api/reminders/{own.json()['id']}").status_code, 404)
        finally:
            other.close()


if __name__ == "__main__":
    unittest.main()
