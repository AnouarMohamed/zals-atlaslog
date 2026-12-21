import os
import re
import secrets
import unittest
from unittest.mock import patch

with patch.dict(os.environ, FLASK_SECRET_KEY=secrets.token_hex(32)):
    from web.app import app


class ApplicationTests(unittest.TestCase):
    def setUp(self):
        self.client = app.app.test_client()

    def token(self, path):
        page = self.client.get(path)
        self.assertEqual(page.status_code, 200)
        return re.search(b'name=csrf value="([^"]+)"', page.data)[1].decode()

    def test_access(self):
        self.assertEqual(self.client.get("/clients").status_code, 401)
        self.assertEqual(self.client.post("/").status_code, 400)
        self.assertEqual(self.client.get("/logout").status_code, 405)

    @patch.object(app, "db")
    def test_login_and_logout(self, db):
        cursor = db.return_value.__enter__.return_value.execute.return_value
        password = secrets.token_hex(12)
        digest = app.hash_password(password)
        self.assertTrue(digest.startswith("$2b$12$"))
        cursor.fetchone.return_value = (digest,)
        form = dict(username="agent.zals", password="wrong", csrf=self.token("/"))
        self.assertIn(b"invalides", self.client.post("/", data=form).data)
        form["password"] = password
        self.assertEqual(self.client.post("/", data=form).location, "/clients")
        cursor.fetchall.return_value = [("<test>", "a@example.invalid", "Rabat",
                                         "TEST-123456", "TEST-998877")]
        with patch.dict(os.environ, MASKING="on"):
            page = self.client.get("/clients")
            self.assertIn(b"3456", page.data)
            self.assertNotIn(b"TEST-", page.data)
            self.assertIn(b"&lt;test&gt;", page.data)
            self.assertEqual(page.headers["Cache-Control"], "no-store")
        result = self.client.post("/logout", data={"csrf": self.token("/clients")})
        self.assertEqual(result.status_code, 302)
        self.assertEqual(self.client.get("/clients").status_code, 401)

    def test_limits(self):
        self.assertNotIn("12", app.mask("12"))
        for bad in ("short", "é" * 37):
            with self.assertRaises(ValueError):
                app.hash_password(bad)
