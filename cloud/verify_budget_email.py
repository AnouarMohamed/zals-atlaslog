#!/usr/bin/env python3
"""Request or check verification for the existing AtlasLog budget recipient."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import tempfile

from audit_account import redact
from configure_budget import BUDGET_NAME, NOTIFICATION, USER_NAME


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--check", action="store_true", help="Read status without sending an email")
    args = parser.parse_args()
    env = dict(os.environ, AWS_PAGER="", AWS_MAX_ATTEMPTS="1")
    base = ["aws", "--profile", args.profile, "--region", "us-east-1", "--no-cli-pager",
            "--cli-connect-timeout", "10", "--cli-read-timeout", "30"]
    report = {"captured_at_utc": datetime.now(timezone.utc).isoformat(),
              "budget_name": BUDGET_NAME, "status": "incomplete", "verification_email_requested": False}

    def call(service, operation, payload=None):
        command = base + [service, operation, "--output", "json"]
        if payload is None:
            result = subprocess.run(command, capture_output=True, text=True, stdin=subprocess.DEVNULL,
                                    timeout=90, env=env)
        else:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".json",
                                             prefix="atlaslog-email-") as request:
                request.write(json.dumps(payload)); request.flush()
                os.chmod(request.name, 0o600)
                result = subprocess.run(command + ["--cli-input-json", Path(request.name).as_uri()],
                                        capture_output=True, text=True, stdin=subprocess.DEVNULL,
                                        timeout=90, env=env)
        if result.returncode:
            raise RuntimeError(f"{service} {operation}\n{result.stderr.strip()}")
        return json.loads(result.stdout) if result.stdout.strip() else {}

    try:
        identity = call("sts", "get-caller-identity")
        if not identity.get("Arn", "").endswith(f":user/{USER_NAME}"):
            raise RuntimeError("The profile does not match the expected IAM user.")
        subscribers = call("budgets", "describe-subscribers-for-notification",
                           {"AccountId": identity["Account"], "BudgetName": BUDGET_NAME,
                            "Notification": NOTIFICATION}).get("Subscribers", [])
        addresses = [entry["Address"] for entry in subscribers if entry.get("SubscriptionType") == "EMAIL"]
        if len(addresses) != 1:
            raise RuntimeError("Expected exactly one email recipient on the AtlasLog budget.")
        contacts = call("notificationscontacts", "list-email-contacts").get("emailContacts", [])
        matches = [entry for entry in contacts if entry.get("address", "").lower() == addresses[0].lower()]
        if not matches:
            raise RuntimeError("The budget recipient has no registered email contact. Check its budget details.")
        active = [entry for entry in matches if entry.get("status", "").lower() == "active"]
        contact = active[0] if active else matches[0]
        report["contact_status"] = contact.get("status", "unknown")
        if active:
            report["status"] = "verified"
            print("The budget email address is verified. Alert delivery remains a separate check.")
        elif args.check:
            report["status"] = "awaiting_confirmation"
            print("The email address is not verified yet. Open the AWS verification email and confirm it.")
        else:
            call("notificationscontacts", "send-activation-code", {"arn": contact["arn"]})
            report["verification_email_requested"] = True
            report["status"] = "awaiting_confirmation"
            print("AWS verification email requested for the existing budget recipient.")
            print("Open that email, follow its verification link and sign into the same AWS account.")
            print("Do not paste the verification link or any code into chat.")
    except (RuntimeError, OSError, subprocess.TimeoutExpired, ValueError, KeyError) as exc:
        report["error"] = str(exc)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    output = Path(__file__).resolve().parents[1] / "evidence" / "P6" / f"P6-00-02-activation_PC-ANOUAR_{stamp}_anouar.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(redact(report), indent=2) + "\n")
    output.chmod(0o600)
    print(f"Saved status to {output}")
    if report["status"] == "incomplete":
        raise SystemExit("Email verification setup is incomplete. Review the saved error.")


if __name__ == "__main__":
    main()
