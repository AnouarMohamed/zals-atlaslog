import os
from pathlib import Path
import secrets
import tempfile
import unittest
from unittest.mock import patch

with patch.dict(os.environ, FLASK_SECRET_KEY=secrets.token_hex(32)):
    from web.app.app import database_password


class CredentialTests(unittest.TestCase):
    def test_legacy(self):
        with patch.dict(os.environ, {"DB_PASSWORD": "fixture"}, clear=True):
            self.assertEqual(database_password(), "fixture")

    def test_file(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.dict(os.environ, {"CREDENTIALS_DIRECTORY": folder}, clear=True):
                with self.assertRaises(FileNotFoundError):
                    database_password()
                path = Path(folder, "db_password")
                path.write_text(" fixture \n")
                self.assertEqual(database_password(), " fixture ")
                path.write_text("")
                with self.assertRaises(RuntimeError):
                    database_password()
                os.environ["DB_PASSWORD"] = "legacy"
                with self.assertRaises(RuntimeError):
                    database_password()
