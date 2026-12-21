#!/usr/bin/env python3
"""Collect read-only AWS account and AtlasLog resource metadata, with redaction."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess


def redact(value):
    text = json.dumps(value, ensure_ascii=False)
    text = re.sub(r"(?<!\d)\d{12}(?!\d)", "<ACCOUNT_ID>", text)
    text = re.sub(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b", "<ACCESS_KEY_ID>", text)
    text = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "<EMAIL>", text)
    return json.loads(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, help="AWS CLI profile to inspect")
    parser.add_argument("--region", default="eu-west-3")
    args = parser.parse_args()
    checks = {}
    base = ["aws", "--profile", args.profile, "--region", args.region,
            "--no-cli-pager", "--cli-connect-timeout", "10", "--cli-read-timeout", "20"]
    env = dict(os.environ, AWS_PAGER="", AWS_MAX_ATTEMPTS="1")

    def query(label, *command):
        print(f"Reading {label}", flush=True)
        try:
            result = subprocess.run(base + list(command) + ["--output", "json"],
                                    capture_output=True, text=True, timeout=90, env=env)
        except (OSError, subprocess.TimeoutExpired) as exc:
            checks[label] = {"status": "unavailable", "error": str(exc)}
            return None
        if result.returncode:
            checks[label] = {"status": "unavailable", "exit_code": result.returncode,
                             "error": result.stderr.strip()}
            return None
        try:
            data = json.loads(result.stdout)
        except json.JSONDecodeError:
            checks[label] = {"status": "unavailable", "error": "AWS CLI did not return JSON"}
            return None
        checks[label] = {"status": "read", "data": data}
        return data

    now = datetime.now(timezone.utc)
    identity = query("caller_identity", "sts", "get-caller-identity")
    if identity is not None:
        query("account_aliases", "iam", "list-account-aliases")
        query("root_security_summary", "iam", "get-account-summary", "--query",
              "SummaryMap.{RootMFA:AccountMFAEnabled,RootAccessKeys:AccountAccessKeysPresent,Users:Users}")
        users = query("iam_usernames", "iam", "list-users", "--query", "Users[].UserName")
        if users:
            for username in users:
                if username.lower().startswith("anouar") or username == "svc-backup-grp04":
                    query(f"mfa_count_{username}", "iam", "list-mfa-devices", "--user-name",
                          username, "--query", "length(MFADevices)")
                    query(f"groups_{username}", "iam", "list-groups-for-user", "--user-name",
                          username, "--query", "Groups[].GroupName")
        query("atlaslog_buckets", "s3api", "list-buckets", "--query",
              "Buckets[?starts_with(Name, 'atlaslog-')].Name")
        query("atlaslog_vpc", "ec2", "describe-vpcs", "--filters",
              "Name=tag:Name,Values=vpc-atlaslog-grp04", "--query",
              "Vpcs[].{VpcId:VpcId,CIDR:CidrBlock,State:State}")
        query("atlaslog_trail", "cloudtrail", "describe-trails", "--query",
              "trailList[?Name=='trail-atlaslog-grp04'].{Name:Name,MultiRegion:IsMultiRegionTrail,Bucket:S3BucketName,Validation:LogFileValidationEnabled}")
        query("budgets", "budgets", "describe-budgets", "--account-id", identity["Account"],
              "--query", "Budgets[].{Name:BudgetName,Limit:BudgetLimit,Type:BudgetType,Period:TimeUnit}")
    report = redact({"captured_at_utc": now.isoformat(), "profile": args.profile,
                     "region": args.region, "read_only": True, "checks": checks})
    root = Path(__file__).resolve().parents[1]
    report_kind = "audit" if identity is not None else "erreur"
    destination = root / "evidence" / "P6" / f"P6-00-01-{report_kind}_PC-ANOUAR_{now:%Y%m%d}_anouar.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    destination.chmod(0o600)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"Saved redacted read-only audit to {destination}")
    if identity is None:
        raise SystemExit("Account identity was not verified. No AWS configuration changes were attempted.")


if __name__ == "__main__":
    main()
