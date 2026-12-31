import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend import auth
import main


class AuthApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db_patch = patch.object(auth, "DB", Path(self.temp.name) / "users.sqlite3")
        self.db_patch.start()
        self.env_patch = patch.dict(os.environ, {"JATAYU_SESSION_SECRET": "test-session-secret-" + "z" * 40})
        self.env_patch.start()
        self.jobs_patch = patch.dict(main.JOBS, {}, clear=True)
        self.jobs_patch.start()
        self.no_generation = patch.object(main, "run_job", lambda jid, req: None)
        self.no_generation.start()
        self.client = TestClient(main.app)

    def tearDown(self):
        self.client.close()
        self.no_generation.stop()
        self.jobs_patch.stop()
        self.env_patch.stop()
        self.db_patch.stop()
        self.temp.cleanup()

    def register(self, username):
        return self.client.post("/api/auth/register", json={
            "username": username, "password": "a-unique-long-password"
        })

    def test_register_sets_http_only_session_and_me(self):
        response = self.register("alpha_user")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertIn("httponly", response.headers.get("set-cookie", "").lower())
        self.assertTrue(self.client.get("/api/auth/me").json()["authenticated"])

    def test_duplicate_registration_rejected(self):
        self.assertEqual(self.register("alpha_user").status_code, 200)
        self.assertEqual(self.register("alpha_user").status_code, 400)

    def test_login_and_logout(self):
        self.register("alpha_user")
        self.client.post("/api/auth/logout")
        self.assertFalse(self.client.get("/api/auth/me").json()["authenticated"])
        response = self.client.post("/api/auth/login", json={
            "username": "alpha_user", "password": "a-unique-long-password"
        })
        self.assertEqual(response.status_code, 200, response.text)
        self.assertTrue(self.client.get("/api/auth/me").json()["authenticated"])

    def test_jobs_require_login_and_are_owner_scoped(self):
        payload = {"category":"Nature","subtopic":"Western Ghats","format":"short"}
        self.assertEqual(self.client.post("/api/jobs", json=payload).status_code, 401)
        self.register("alpha_user")
        created = self.client.post("/api/jobs", json=payload)
        self.assertEqual(created.status_code, 200, created.text)
        jid = created.json()["job_id"]
        self.client.post("/api/auth/logout")
        self.register("beta_user")
        self.assertEqual(self.client.get(f"/api/jobs/{jid}").status_code, 404)
        self.assertEqual(self.client.get(f"/api/jobs/{jid}/download").status_code, 404)


if __name__ == "__main__":
    unittest.main()
