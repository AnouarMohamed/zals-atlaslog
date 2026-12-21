import os
import secrets
import unittest
from unittest.mock import patch

with patch.dict(os.environ, FLASK_SECRET_KEY=secrets.token_hex(32)):
    from web.app import app


class MaskingTests(unittest.TestCase):
    @patch.object(app, "db")
    def test_display_modes(self, db):
        client = app.app.test_client()
        with client.session_transaction() as session:
            session["user"] = "agent.zals"
            session["csrf"] = secrets.token_urlsafe()
        cursor = db.return_value.__enter__.return_value.execute.return_value
        cursor.fetchall.return_value = [
            ("Client", "a@example.invalid", "Rabat", "TEST-AB123456", "TEST-49709876")
        ]
        for mode in (None, "on", "off", "unexpected"):
            with self.subTest(mode=mode), patch.dict(os.environ):
                if mode is None:
                    os.environ.pop("MASKING", None)
                else:
                    os.environ["MASKING"] = mode
                page = client.get("/clients")
                self.assertEqual(page.status_code, 200)
                for field in (b"TEST-AB123456", b"TEST-49709876"):
                    self.assertIn(field[-4:], page.data)
                    self.assertEqual(field in page.data, mode == "off")
