import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend import auth


class AuthTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db_patch = patch.object(auth, "DB", Path(self.temp.name) / "test.sqlite3")
        self.db_patch.start()
        self.env_patch = patch.dict(os.environ, {"JATAYU_SESSION_SECRET": "test-only-secret-" + "x" * 40})
        self.env_patch.start()

    def tearDown(self):
        self.env_patch.stop()
        self.db_patch.stop()
        self.temp.cleanup()

    def test_register_and_verify_password(self):
        user = auth.create_user("test_user", "a-long-test-password")
        self.assertEqual(user["username"], "test_user")
        self.assertEqual(auth.verify_user("test_user", "a-long-test-password")["id"], user["id"])
        self.assertIsNone(auth.verify_user("test_user", "wrong-long-password"))

    def test_duplicate_username_is_rejected(self):
        auth.create_user("test_user", "a-long-test-password")
        with self.assertRaises(ValueError):
            auth.create_user("test_user", "another-long-password")

    def test_signed_session_and_tamper_detection(self):
        user = auth.create_user("test_user", "a-long-test-password")
        token = auth.issue_session(user["id"])
        self.assertEqual(auth.read_session(token), user["id"])
        self.assertIsNone(auth.read_session(token + "tampered"))

    def test_invalid_username_and_short_password_are_rejected(self):
        with self.assertRaises(ValueError):
            auth.create_user("x", "a-long-test-password")
        with self.assertRaises(ValueError):
            auth.create_user("valid_user", "short")


if __name__ == "__main__":
    unittest.main()
