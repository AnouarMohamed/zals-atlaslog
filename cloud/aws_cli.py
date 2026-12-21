"""AWS CLI calls with private JSON request files and captured responses."""
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


class AWSCommandError(RuntimeError):
    def __init__(self, service, operation, message, returncode):
        super().__init__(f"{service} {operation}\n{message}")
        self.returncode = returncode
        match = re.search(r"\(([A-Za-z0-9]+)\)", message)
        self.code = match.group(1) if match else "CLIError"


class AWSCLI:
    def __init__(self, profile, region="eu-west-3"):
        self.base = ["aws", "--profile", profile, "--region", region, "--no-cli-pager",
                     "--cli-connect-timeout", "10", "--cli-read-timeout", "30"]
        self.env = dict(os.environ, AWS_PAGER="", AWS_MAX_ATTEMPTS="2")

    def call(self, service, operation, payload=None, *, extra=(), unsigned=False):
        command = self.base + (["--no-sign-request"] if unsigned else [])
        command += [service, operation, "--output", "json"]
        if payload is None:
            result = subprocess.run(command + list(extra), stdin=subprocess.DEVNULL,
                                    capture_output=True, text=True, timeout=180, env=self.env)
        else:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".json",
                                             prefix="atlaslog-request-") as request:
                request.write(json.dumps(payload)); request.flush()
                os.chmod(request.name, 0o600)
                result = subprocess.run(command + ["--cli-input-json", Path(request.name).as_uri()] + list(extra),
                                        stdin=subprocess.DEVNULL, capture_output=True, text=True,
                                        timeout=180, env=self.env)
        if result.returncode:
            raise AWSCommandError(service, operation, result.stderr.strip(), result.returncode)
        return json.loads(result.stdout) if result.stdout.strip() else {}
