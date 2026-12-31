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
        self.temp=tempfile.TemporaryDirectory()
        self.db_patch=patch.object(auth,"DB",Path(self.temp.name)/"users.sqlite3"); self.db_patch.start()
        self.env_patch=patch.dict(os.environ,{"JATAYU_SESSION_SECRET":"test-session-secret-"+"z"*40}); self.env_patch.start()
        self.jobs_patch=patch.dict(main.JOBS,{},clear=True); self.jobs_patch.start()
        self.no_generation=patch.object(main,"run_job",lambda jid,req:None); self.no_generation.start()
        auth.create_user("owner","a-unique-long-password")
        self.client=TestClient(main.app)

    def tearDown(self):
        self.client.close(); self.no_generation.stop(); self.jobs_patch.stop()
        self.env_patch.stop(); self.db_patch.stop(); self.temp.cleanup()

    def test_public_registration_is_disabled(self):
        r=self.client.post("/api/auth/register",json={"username":"intruder","password":"a-unique-long-password"})
        self.assertEqual(r.status_code,403)

    def test_owner_login_logout_and_me(self):
        r=self.client.post("/api/auth/login",json={"username":"owner","password":"a-unique-long-password"})
        self.assertEqual(r.status_code,200,r.text)
        self.assertIn("httponly",r.headers.get("set-cookie","").lower())
        self.assertTrue(self.client.get("/api/auth/me").json()["authenticated"])
        self.client.post("/api/auth/logout")
        self.assertFalse(self.client.get("/api/auth/me").json()["authenticated"])

    def test_jobs_require_login_and_are_owner_scoped(self):
        payload={"category":"Nature","subtopic":"Western Ghats","format":"short"}
        self.assertEqual(self.client.post("/api/jobs",json=payload).status_code,401)
        self.client.post("/api/auth/login",json={"username":"owner","password":"a-unique-long-password"})
        created=self.client.post("/api/jobs",json=payload)
        self.assertEqual(created.status_code,200,created.text)
        jid=created.json()["job_id"]
        self.client.post("/api/auth/logout")
        self.assertEqual(self.client.get(f"/api/jobs/{jid}").status_code,401)
        self.assertEqual(self.client.get(f"/api/jobs/{jid}/download").status_code,401)

if __name__=="__main__": unittest.main()
