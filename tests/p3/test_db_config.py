"""Offline checks only. PostgreSQL acceptance tests still run on atl-db."""
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "db" / "postgresql"


class DatabaseConfigTest(unittest.TestCase):
    def test_password_format(self):
        schema = (DB / "schema.sql").read_text(encoding="utf8")
        pattern = re.search(r"password_hash ~ '([^']+)'", schema)[1]
        sample = "$2b$12$" + "." * 53
        self.assertRegex(sample, pattern)
        for invalid in ("plaintext", "$2b$12$", sample[:-1], sample + ".",
                        sample.replace("12", "10"), sample[:-1] + "!"):
            with self.subTest(value=invalid):
                self.assertNotRegex(invalid, pattern)

    def test_web_access(self):
        rules = (DB / "pg_hba.conf").read_text(encoding="utf8").splitlines()
        remote = [line.split() for line in rules if line.strip().startswith("host")]
        self.assertEqual(remote, [
            ["hostssl", "atlasapp", "svc-web", "10.100.0.66/32", "scram-sha-256"]
        ])
        env = dict(line.split("=", 1) for line in
                   (ROOT / "web/app/env.example").read_text().splitlines())
        self.assertEqual(env["DB_SSLMODE"], "verify-full")
        config = (DB / "99-zals.conf").read_text(encoding="utf8")
        self.assertRegex(config, rf"(?m)^listen_addresses\s*=\s*'{re.escape(env['DB_HOST'])}'")
