#!/usr/bin/env python3
"""Configure the AtlasLog monthly cost alert, preserving other budgets."""
import argparse
from datetime import datetime, timezone
from decimal import Decimal
from getpass import getpass
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time

from audit_account import redact

BUDGET_NAME = "atlaslog-budget-grp04"
USER_NAME = "anouar.mohamed"
NOTIFICATION = {"NotificationType": "ACTUAL", "ComparisonOperator": "GREATER_THAN",
                "Threshold": 100, "ThresholdType": "PERCENTAGE"}


class AWSFailure(RuntimeError):
    pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True)
    args = parser.parse_args()
    base = ["aws", "--profile", args.profile, "--region", "eu-west-3", "--no-cli-pager",
            "--cli-connect-timeout", "10", "--cli-read-timeout", "30"]
    env = dict(os.environ, AWS_PAGER="", AWS_MAX_ATTEMPTS="2")
    report = {"captured_at_utc": datetime.now(timezone.utc).isoformat(),
              "profile": args.profile, "budget_name": BUDGET_NAME,
              "scope": "whole account, costs before credits and refunds",
              "status": "incomplete", "changes": []}

    def call(service, operation, payload=None):
        command = base + [service, operation, "--output", "json"]
        if payload is None:
            result = subprocess.run(command, stdin=subprocess.DEVNULL,
                                    capture_output=True, text=True, timeout=120, env=env)
        else:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".json",
                                             prefix="atlaslog-budget-") as request:
                request.write(json.dumps(payload))
                request.flush()
                os.chmod(request.name, 0o600)
                command += ["--cli-input-json", Path(request.name).as_uri()]
                result = subprocess.run(command, stdin=subprocess.DEVNULL,
                                        capture_output=True, text=True, timeout=120, env=env)
        if result.returncode:
            raise AWSFailure(f"{service} {operation}\n{result.stderr.strip()}")
        return json.loads(result.stdout) if result.stdout.strip() else {}

    def optional_read(service, operation, payload):
        try:
            return {"status": "read", "data": call(service, operation, payload)}
        except AWSFailure as exc:
            return {"status": "unavailable", "error": str(exc)}

    try:
        identity = call("sts", "get-caller-identity")
        if not identity.get("Arn", "").endswith(f":user/{USER_NAME}"):
            raise AWSFailure(f"Expected the IAM user {USER_NAME}. No changes attempted.")
        account = identity["Account"]
        report["identity"] = identity
        summary = call("iam", "get-account-summary")["SummaryMap"]
        report["root_security"] = {key: summary.get(key) for key in
                                   ["AccountMFAEnabled", "AccountAccessKeysPresent"]}
        if summary.get("AccountMFAEnabled") != 1 or summary.get("AccountAccessKeysPresent") != 0:
            raise AWSFailure("Root security differs from the reviewed audit. No changes attempted.")
        devices = call("iam", "list-mfa-devices", {"UserName": USER_NAME})["MFADevices"]
        report["user_mfa_count"] = len(devices)
        if not devices:
            raise AWSFailure("The IAM user has no MFA device. No changes attempted.")

        groups = call("iam", "list-groups-for-user", {"UserName": USER_NAME})["Groups"]
        report["group_policy_review"] = {}
        for group in groups:
            name = group["GroupName"]
            managed = optional_read("iam", "list-attached-group-policies", {"GroupName": name})
            inline = optional_read("iam", "list-group-policies", {"GroupName": name})
            documents = {}
            if inline["status"] == "read":
                for policy in inline["data"].get("PolicyNames", []):
                    documents[policy] = optional_read("iam", "get-group-policy",
                                                      {"GroupName": name, "PolicyName": policy})
            report["group_policy_review"][name] = {"managed": managed, "inline": documents,
                                                   "inline_listing": inline}

        account_budget = {"AccountId": account, "BudgetName": BUDGET_NAME}
        try:
            budget = call("budgets", "describe-budget", account_budget)["Budget"]
        except AWSFailure as exc:
            if "NotFoundException" not in str(exc):
                raise
            budget = None
        if budget is not None:
            valid = (budget.get("BudgetType") == "COST" and budget.get("TimeUnit") == "MONTHLY"
                     and budget.get("BudgetLimit", {}).get("Unit") == "USD"
                     and Decimal(budget.get("BudgetLimit", {}).get("Amount", "0")) == Decimal("1")
                     and not budget.get("CostFilters") and not budget.get("FilterExpression"))
            if not valid:
                raise AWSFailure("The AtlasLog budget name already exists with different settings. Review before replacing it.")
            cost_types = budget.get("CostTypes", {})
            if cost_types.get("IncludeCredit", True) or cost_types.get("IncludeRefund", True):
                raise AWSFailure("The existing AtlasLog budget includes credits or refunds. Review before changing its cost basis.")

        print("Configuring atlaslog-budget-grp04, USD 1 per month across this account.")
        print("Credits and refunds are excluded. Existing budgets remain in place.")
        print("An alert may arrive after costs exceed the threshold. Charges can continue.")
        email = getpass("Email address for this alert (hidden input): ").strip()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            raise AWSFailure("No valid email address supplied. No budget changes attempted.")
        subscriber = {"SubscriptionType": "EMAIL", "Address": email}
        if budget is None:
            payload = {"AccountId": account,
                       "Budget": {"BudgetName": BUDGET_NAME,
                                  "BudgetLimit": {"Amount": "1", "Unit": "USD"},
                                  "TimeUnit": "MONTHLY", "BudgetType": "COST",
                                  "CostTypes": {"IncludeCredit": False, "IncludeRefund": False,
                                                "UseBlended": False, "UseAmortized": False}},
                       "NotificationsWithSubscribers": [{"Notification": NOTIFICATION,
                                                           "Subscribers": [subscriber]}],
                       "ResourceTags": [{"Key": "projet", "Value": "atlaslog"},
                                        {"Key": "groupe", "Value": "grp04"}]}
            call("budgets", "create-budget", payload)
            report["changes"].append("Created AtlasLog monthly USD 1 budget with email alert")
        else:
            notifications = call("budgets", "describe-notifications-for-budget", account_budget).get("Notifications", [])
            exists = any(all(item.get(key) == value for key, value in NOTIFICATION.items())
                         for item in notifications)
            if not exists:
                call("budgets", "create-notification", dict(account_budget, Notification=NOTIFICATION,
                                                             Subscribers=[subscriber]))
                report["changes"].append("Added actual-cost notification to existing AtlasLog budget")
            else:
                subscribers = call("budgets", "describe-subscribers-for-notification",
                                   dict(account_budget, Notification=NOTIFICATION)).get("Subscribers", [])
                present = any(item.get("SubscriptionType") == "EMAIL" and
                              item.get("Address", "").lower() == email.lower() for item in subscribers)
                if not present:
                    call("budgets", "create-subscriber", dict(account_budget, Notification=NOTIFICATION,
                                                               Subscriber=subscriber))
                    report["changes"].append("Added selected email subscriber to AtlasLog budget")

        for attempt in range(5):
            try:
                verified_budget = call("budgets", "describe-budget", account_budget)["Budget"]
                verified_subscribers = call("budgets", "describe-subscribers-for-notification",
                                            dict(account_budget, Notification=NOTIFICATION)).get("Subscribers", [])
                present = any(item.get("SubscriptionType") == "EMAIL" and
                              item.get("Address", "").lower() == email.lower() for item in verified_subscribers)
                valid = (verified_budget.get("BudgetType") == "COST" and
                         verified_budget.get("TimeUnit") == "MONTHLY" and
                         verified_budget.get("BudgetLimit", {}).get("Unit") == "USD" and
                         Decimal(verified_budget.get("BudgetLimit", {}).get("Amount", "0")) == Decimal("1") and
                         not verified_budget.get("CostFilters") and not verified_budget.get("FilterExpression") and
                         verified_budget.get("CostTypes", {}).get("IncludeCredit") is False and
                         verified_budget.get("CostTypes", {}).get("IncludeRefund") is False)
                if present and valid:
                    report["verified_budget"] = verified_budget
                    report["verified_notification"] = NOTIFICATION
                    report["verified_subscribers"] = verified_subscribers
                    report["status"] = "verified"
                    break
            except AWSFailure:
                if attempt == 4:
                    raise
            time.sleep(2)
        if report["status"] != "verified":
            raise AWSFailure("Budget settings or subscriber could not be verified after the change.")
    except (AWSFailure, subprocess.TimeoutExpired, OSError, ValueError, KeyError) as exc:
        report["error"] = str(exc)
    safe_report = redact(report)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    suffix = "budget" if report["status"] == "verified" else "budgeterreur"
    destination = Path(__file__).resolve().parents[1] / "evidence" / "P6" / f"P6-00-02-{suffix}_PC-ANOUAR_{stamp}_anouar.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(safe_report, ensure_ascii=False, indent=2) + "\n")
    destination.chmod(0o600)
    print(json.dumps(safe_report, ensure_ascii=False, indent=2))
    print(f"Saved redacted result to {destination}")
    if report["status"] != "verified":
        raise SystemExit("Budget setup is incomplete. Review the recorded error before continuing.")


if __name__ == "__main__":
    main()
