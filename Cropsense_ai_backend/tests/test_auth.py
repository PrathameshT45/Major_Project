from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from fastapi.testclient import TestClient

from app.db.database import init_db
from app.main import app


class AuthenticationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "auth_test.db"
        self.env = patch.dict(
            os.environ,
            {
                "CROPSENSE_DB_PATH": str(self.db_path),
                "AUTH_COOKIE_SECURE": "false",
                "AUTH_EXPOSE_RESET_URL": "true",
                "FRONTEND_BASE_URL": "http://127.0.0.1:5173",
            },
        )
        self.env.start()
        init_db(self.db_path)
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.client.close()
        self.env.stop()
        self.temp_dir.cleanup()

    def signup(self, email: str = "farmer@example.com", password: str = "Farmer123!") -> dict:
        return self.client.post(
            "/api/auth/signup",
            json={
                "name": "Rajan Kumar",
                "email": email,
                "password": password,
                "agreedToTerms": True,
            },
        )

    def test_signup_creates_http_only_session_and_me_returns_user(self) -> None:
        response = self.signup()
        self.assertEqual(response.status_code, 201, response.text)
        self.assertEqual(response.json()["user"]["email"], "farmer@example.com")
        self.assertIn("HttpOnly", response.headers["set-cookie"])
        self.assertIn("SameSite=lax", response.headers["set-cookie"])

        session = self.client.get("/api/auth/me")
        self.assertEqual(session.status_code, 200)
        self.assertEqual(session.json()["user"]["name"], "Rajan Kumar")

    def test_duplicate_email_returns_field_error(self) -> None:
        self.assertEqual(self.signup().status_code, 201)
        duplicate = self.signup()
        self.assertEqual(duplicate.status_code, 409)
        self.assertEqual(duplicate.json()["detail"]["code"], "EMAIL_TAKEN")
        self.assertIn("email", duplicate.json()["detail"]["field_errors"])

    def test_weak_password_and_missing_terms_are_rejected(self) -> None:
        weak = self.signup(password="weak")
        self.assertEqual(weak.status_code, 422)

        missing_terms = self.client.post(
            "/api/auth/signup",
            json={
                "name": "Rajan Kumar",
                "email": "terms@example.com",
                "password": "Farmer123!",
                "agreedToTerms": False,
            },
        )
        self.assertEqual(missing_terms.status_code, 422)

    def test_signin_rejects_bad_credentials_and_signout_clears_session(self) -> None:
        self.assertEqual(self.signup().status_code, 201)
        self.client.post("/api/auth/signout")

        invalid = self.client.post(
            "/api/auth/signin",
            json={"email": "farmer@example.com", "password": "Wrong123!"},
        )
        self.assertEqual(invalid.status_code, 401)
        self.assertEqual(invalid.json()["detail"]["code"], "INVALID_CREDENTIALS")

        valid = self.client.post(
            "/api/auth/signin",
            json={
                "email": "FARMER@example.com",
                "password": "Farmer123!",
                "remember": True,
            },
        )
        self.assertEqual(valid.status_code, 200)
        self.assertEqual(self.client.get("/api/auth/me").status_code, 200)

        signout = self.client.post("/api/auth/signout")
        self.assertEqual(signout.status_code, 204)
        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)

    def test_forgot_password_does_not_enumerate_unknown_email(self) -> None:
        unknown = self.client.post(
            "/api/auth/forgot-password",
            json={"email": "unknown@example.com"},
        )
        self.assertEqual(unknown.status_code, 200)
        self.assertIsNone(unknown.json()["reset_url"])

    def test_password_reset_token_is_single_use_and_invalidates_sessions(self) -> None:
        self.assertEqual(self.signup().status_code, 201)
        forgot = self.client.post(
            "/api/auth/forgot-password",
            json={"email": "farmer@example.com"},
        )
        reset_url = forgot.json()["reset_url"]
        self.assertIsNotNone(reset_url)
        token = parse_qs(urlsplit(reset_url).query)["token"][0]

        reset = self.client.post(
            "/api/auth/reset-password",
            json={"token": token, "password": "NewFarmer456!"},
        )
        self.assertEqual(reset.status_code, 204)
        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)

        reused = self.client.post(
            "/api/auth/reset-password",
            json={"token": token, "password": "Another789!"},
        )
        self.assertEqual(reused.status_code, 400)
        self.assertEqual(reused.json()["detail"]["code"], "RESET_TOKEN_INVALID")

        old_password = self.client.post(
            "/api/auth/signin",
            json={"email": "farmer@example.com", "password": "Farmer123!"},
        )
        self.assertEqual(old_password.status_code, 401)
        new_password = self.client.post(
            "/api/auth/signin",
            json={"email": "farmer@example.com", "password": "NewFarmer456!"},
        )
        self.assertEqual(new_password.status_code, 200)

    def test_https_deployment_defaults_cookie_samesite_to_none_with_secure(self) -> None:
        with patch.dict(os.environ, {"AUTH_COOKIE_SECURE": "true"}, clear=False):
            os.environ.pop("AUTH_COOKIE_SAMESITE", None)
            response = self.signup(email="deploy@example.com")
            self.assertEqual(response.status_code, 201)
            set_cookie = response.headers["set-cookie"]
            self.assertIn("Secure", set_cookie)
            self.assertIn("SameSite=none", set_cookie)

        with patch.dict(
            os.environ,
            {"AUTH_COOKIE_SECURE": "true", "AUTH_COOKIE_SAMESITE": "lax"},
            clear=False,
        ):
            response = self.signup(email="deploy-lax@example.com")
            self.assertEqual(response.status_code, 201)
            set_cookie = response.headers["set-cookie"]
            self.assertIn("Secure", set_cookie)
            self.assertIn("SameSite=lax", set_cookie)


if __name__ == "__main__":
    unittest.main()
