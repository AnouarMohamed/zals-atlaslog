#!/usr/bin/env python3
"""Configure and verify the GRP04 document and backup buckets."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile

from audit_account import redact
from aws_cli import AWSCLI, AWSCommandError

REGION = "eu-west-3"
GROUP = "grp04"
BACKUP_USER = "svc-backup-grp04"
BACKUP_POLICY = "restic-grp04"
PUBLIC_BLOCK = {"BlockPublicAcls": True, "IgnorePublicAcls": True,
                "BlockPublicPolicy": True, "RestrictPublicBuckets": True}


def bucket_policy(bucket, account):
    resources = [f"arn:aws:s3:::{bucket}", f"arn:aws:s3:::{bucket}/*"]
    return {"Version": "2012-10-17", "Statement": [
        {"Sid": "DenyInsecureTransport", "Effect": "Deny", "Principal": "*", "Action": "s3:*",
         "Resource": resources, "Condition": {"Bool": {"aws:SecureTransport": "false"}}},
        {"Sid": "DenyOutsideAccount", "Effect": "Deny", "Principal": "*", "Action": "s3:*",
         "Resource": resources, "Condition": {"StringNotEquals": {"aws:PrincipalAccount": account}}},
    ]}


def policy_matches(actual, expected):
    statements = {item.get("Sid"): item for item in actual.get("Statement", [])}
    for wanted in expected["Statement"]:
        got = statements.get(wanted["Sid"], {})
        if got.get("Principal") not in ("*", {"AWS": "*"}):
            return False
        if any(got.get(key) != wanted[key] for key in ["Effect", "Action", "Condition"]):
            return False
        if set(got.get("Resource", [])) != set(wanted["Resource"]):
            return False
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--capture", action="store_true", help="Open the S3 evidence pages after verification")
    args = parser.parse_args()
    os.umask(0o077)
    root = Path(__file__).resolve().parents[1]
    state_path = root / "cloud/resources.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {
        "group": GROUP, "region": REGION, "buckets": {}}
    if state.get("group") != GROUP or state.get("region") != REGION:
        raise SystemExit("Resource records refer to another group or region. Review before continuing.")
    cli = AWSCLI(args.profile, REGION)
    report = {"captured_at_utc": datetime.now(timezone.utc).isoformat(),
              "profile": args.profile, "region": REGION, "status": "incomplete",
              "buckets": {}, "public_access_tests": [], "changes": []}

    def save_state():
        state_path.write_text(json.dumps(state, indent=2) + "\n")

    def expect_denied(label, operation, payload, *, extra=(), unsigned=False, codes=("AccessDenied",)):
        try:
            cli.call("s3api", operation, payload, extra=extra, unsigned=unsigned)
        except AWSCommandError as exc:
            if exc.code not in codes:
                raise
            report["public_access_tests"].append({"test": label, "status": "denied",
                                                   "error_code": exc.code, "unsigned": unsigned})
            print(f"{label} denied as expected")
            return
        raise RuntimeError(f"Unexpected success for {label}. Review access controls before continuing.")

    try:
        identity = cli.call("sts", "get-caller-identity")
        if not identity.get("Arn", "").endswith(":user/anouar.mohamed"):
            raise RuntimeError("Expected the anouar.mohamed IAM user. No changes attempted.")
        account = identity["Account"]
        report["identity"] = identity
        owned = {entry["Name"] for entry in cli.call("s3api", "list-buckets").get("Buckets", [])}

        for role, canonical in [("backup", "atlaslog-backup-grp04"),
                                ("documents", "atlaslog-docs-grp04")]:
            bucket = state["buckets"].get(role, {}).get("name", canonical)
            print(f"Preparing {role} bucket {bucket}", flush=True)
            if bucket not in owned:
                for attempt in range(4):
                    try:
                        cli.call("s3api", "create-bucket", {"Bucket": bucket,
                                 "CreateBucketConfiguration": {"LocationConstraint": REGION}})
                        report["changes"].append(f"Created {bucket}")
                        owned.add(bucket)
                        break
                    except AWSCommandError as exc:
                        if exc.code == "BucketAlreadyOwnedByYou":
                            owned.add(bucket)
                            break
                        if exc.code != "BucketAlreadyExists" or attempt == 3:
                            raise
                        bucket = canonical + "-" + secrets.token_hex(3)
            cli.call("s3api", "head-bucket", {"Bucket": bucket, "ExpectedBucketOwner": account})
            location = cli.call("s3api", "get-bucket-location", {"Bucket": bucket}).get("LocationConstraint")
            if location != REGION:
                raise RuntimeError(f"{bucket} is in a different region. It has not been reconfigured.")
            try:
                tags = cli.call("s3api", "get-bucket-tagging", {"Bucket": bucket}).get("TagSet", [])
            except AWSCommandError as exc:
                if exc.code != "NoSuchTagSet":
                    raise
                tags = []
            tag_map = {entry["Key"]: entry["Value"] for entry in tags}
            if (tag_map.get("projet") not in (None, "atlaslog") or
                    tag_map.get("groupe") not in (None, GROUP)):
                raise RuntimeError(f"{bucket} is tagged for another project. No bucket settings changed.")
            state["buckets"][role] = {"name": bucket, "region": REGION}
            save_state()
            cli.call("s3api", "put-public-access-block", {"Bucket": bucket,
                     "PublicAccessBlockConfiguration": PUBLIC_BLOCK})
            cli.call("s3api", "put-bucket-ownership-controls", {"Bucket": bucket,
                     "OwnershipControls": {"Rules": [{"ObjectOwnership": "BucketOwnerEnforced"}]}})
            cli.call("s3api", "put-bucket-encryption", {"Bucket": bucket,
                     "ServerSideEncryptionConfiguration": {"Rules": [
                         {"ApplyServerSideEncryptionByDefault": {"SSEAlgorithm": "AES256"}}]}})
            cli.call("s3api", "put-bucket-versioning", {"Bucket": bucket,
                     "VersioningConfiguration": {"Status": "Enabled"}})
            tag_map.update({"projet": "atlaslog", "groupe": GROUP, "usage": role})
            cli.call("s3api", "put-bucket-tagging", {"Bucket": bucket,
                     "Tagging": {"TagSet": [{"Key": key, "Value": value} for key, value in tag_map.items()]}})
            desired = bucket_policy(bucket, account)
            cli.call("s3api", "put-bucket-policy", {"Bucket": bucket, "Policy": json.dumps(desired)})
            block = cli.call("s3api", "get-public-access-block", {"Bucket": bucket})
            encryption = cli.call("s3api", "get-bucket-encryption", {"Bucket": bucket})
            versioning = cli.call("s3api", "get-bucket-versioning", {"Bucket": bucket})
            ownership = cli.call("s3api", "get-bucket-ownership-controls", {"Bucket": bucket})
            policy = json.loads(cli.call("s3api", "get-bucket-policy", {"Bucket": bucket})["Policy"])
            policy_status = cli.call("s3api", "get-bucket-policy-status", {"Bucket": bucket})
            algorithm = encryption["ServerSideEncryptionConfiguration"]["Rules"][0]["ApplyServerSideEncryptionByDefault"]["SSEAlgorithm"]
            valid = (block.get("PublicAccessBlockConfiguration") == PUBLIC_BLOCK and algorithm == "AES256"
                     and versioning.get("Status") == "Enabled"
                     and ownership.get("OwnershipControls", {}).get("Rules") == [{"ObjectOwnership": "BucketOwnerEnforced"}]
                     and policy_matches(policy, desired)
                     and policy_status.get("PolicyStatus", {}).get("IsPublic") is False)
            if not valid:
                raise RuntimeError(f"Security settings could not be verified for {bucket}.")
            report["buckets"][role] = {"name": bucket, "status": "verified", "public_access_block": block,
                                        "encryption": encryption, "versioning": versioning,
                                        "ownership": ownership, "policy": policy, "policy_status": policy_status}
            state["buckets"][role]["status"] = "verified"
            save_state()

        backup = state["buckets"]["backup"]["name"]
        try:
            user = cli.call("iam", "get-user", {"UserName": BACKUP_USER})["User"]
        except AWSCommandError as exc:
            if exc.code != "NoSuchEntity":
                raise
            user = cli.call("iam", "create-user", {"UserName": BACKUP_USER,
                            "Tags": [{"Key": "projet", "Value": "atlaslog"},
                                     {"Key": "groupe", "Value": GROUP}, {"Key": "usage", "Value": "restic"}]})["User"]
            report["changes"].append(f"Created {BACKUP_USER}")
        attached = cli.call("iam", "list-attached-user-policies", {"UserName": BACKUP_USER}).get("AttachedPolicies", [])
        inline = cli.call("iam", "list-user-policies", {"UserName": BACKUP_USER}).get("PolicyNames", [])
        groups = cli.call("iam", "list-groups-for-user", {"UserName": BACKUP_USER}).get("Groups", [])
        if attached or groups or any(name != BACKUP_POLICY for name in inline):
            raise RuntimeError("Backup user has additional policies or groups. Review before changing its permissions.")
        permission = {"Version": "2012-10-17", "Statement": [
            {"Sid": "ListBucket", "Effect": "Allow", "Action": ["s3:ListBucket", "s3:GetBucketLocation"],
             "Resource": f"arn:aws:s3:::{backup}"},
            {"Sid": "ReadWriteRestic", "Effect": "Allow",
             "Action": ["s3:GetObject", "s3:PutObject", "s3:DeleteObject"],
             "Resource": f"arn:aws:s3:::{backup}/restic/*"}]}
        cli.call("iam", "put-user-policy", {"UserName": BACKUP_USER, "PolicyName": BACKUP_POLICY,
                 "PolicyDocument": json.dumps(permission)})
        verified_policy = cli.call("iam", "get-user-policy", {"UserName": BACKUP_USER,
                                   "PolicyName": BACKUP_POLICY})["PolicyDocument"]
        if verified_policy != permission:
            raise RuntimeError("Backup user policy differs from the requested policy.")
        report["backup_user"] = {"name": user["UserName"], "policy": verified_policy,
                                  "credentials": "This operation creates no access keys. Vault storage and handoff are tracked separately."}
        backup_record = state.setdefault("backup_user", {})
        backup_record["name"] = BACKUP_USER
        backup_record.setdefault("credential_status", "not_issued_by_this_setup")
        save_state()

        docs = state["buckets"]["documents"]["name"]
        key = "archives/doc-test.txt"
        with tempfile.TemporaryDirectory(prefix="atlaslog-s3-check-") as folder:
            document = Path(folder)/"doc-test.txt"
            document.write_text("Document de test AtlasLog GRP04\n")
            cli.call("s3api", "put-object", {"Bucket": docs, "Key": key, "ContentType": "text/plain"},
                     extra=["--body", str(document)])
            # The CLI's streaming get-object command requires explicit flags.
            expect_denied("anonymous_object_read", "get-object", None,
                          extra=["--bucket", docs, "--key", key,
                                 str(Path(folder)/"anonymous.txt")], unsigned=True)
            expect_denied("anonymous_bucket_list", "list-objects-v2", {"Bucket": docs}, unsigned=True)
            try:
                expect_denied("public_object_acl", "put-object-acl", {"Bucket": docs, "Key": key, "ACL": "public-read"},
                              codes=("AccessControlListNotSupported", "AccessDenied"))
            except RuntimeError:
                cli.call("s3api", "put-object-acl", {"Bucket": docs, "Key": key, "ACL": "private"})
                raise
            public = {"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": "*",
                      "Action": "s3:GetObject", "Resource": f"arn:aws:s3:::{docs}/*"}]}
            try:
                expect_denied("public_bucket_policy", "put-bucket-policy", {"Bucket": docs, "Policy": json.dumps(public)})
            finally:
                cli.call("s3api", "put-bucket-policy", {"Bucket": docs, "Policy": json.dumps(bucket_policy(docs, account))})
        report["status"] = "verified"
    except (AWSCommandError, RuntimeError, OSError, subprocess.TimeoutExpired, ValueError, KeyError) as exc:
        report["error"] = str(exc)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    kind = "configuration" if report["status"] == "verified" else "erreur"
    output = root/"evidence"/"P6"/f"P6-S1-01-{kind}_PC-ANOUAR_{stamp}_anouar.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(redact(report), indent=2) + "\n")
    output.chmod(0o600)
    print(json.dumps(redact(report), indent=2))
    print(f"Saved results to {output}")
    if report["status"] != "verified":
        raise SystemExit("Bucket setup is incomplete. Existing resources are preserved for review and retry.")
    if args.capture:
        subprocess.run([sys.executable, str(root/"cloud/capture_console.py"),
                        "--profile", args.profile, "--section", "s3"], check=True)


if __name__ == "__main__":
    main()
