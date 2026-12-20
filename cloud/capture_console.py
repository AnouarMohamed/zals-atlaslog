#!/usr/bin/env python3
"""Capture the real IAM, budget or S3 pages in a separate local Brave window."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import urlsplit

from audit_account import redact

PRIVACY_JS = r"""() => {
  if (window.atlaslogPrivacyObserver) window.atlaslogPrivacyObserver.disconnect();
  const clean = value => value
    .replace(/(?<!\d)\d{4}[- ]?\d{4}[- ]?\d{4}(?!\d)/g, '[ACCOUNT_ID]')
    .replace(/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g, '[EMAIL]');
  const observer = new MutationObserver(() => scrub());
  function scrub() {
    observer.disconnect();
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    for (const node of nodes) {
      if (node.parentElement && /^(SCRIPT|STYLE|NOSCRIPT)$/.test(node.parentElement.tagName)) continue;
      const value = clean(node.nodeValue);
      if (value !== node.nodeValue) node.nodeValue = value;
    }
    for (const element of document.querySelectorAll('input, textarea')) {
      const value = clean(element.value || '');
      if (value !== element.value) element.value = value;
    }
    for (const element of document.querySelectorAll('[title], [aria-label], [alt]')) {
      for (const attribute of ['title', 'aria-label', 'alt']) {
        const value = element.getAttribute(attribute);
        if (value !== null && clean(value) !== value) element.setAttribute(attribute, clean(value));
      }
    }
    observer.observe(document.body, {subtree: true, childList: true, characterData: true, attributes: true});
  }
  window.atlaslogPrivacyObserver = observer;
  scrub();
}"""

PAGES = [
    ("iam-dashboard", "https://console.aws.amazon.com/iam/home#/home", r"MFA|multi.factor"),
    ("iam-user", "https://console.aws.amazon.com/iam/home#/users/details/anouar.mohamed?section=security_credentials", r"MFA|multi.factor"),
    ("budget", "https://console.aws.amazon.com/costmanagement/home#/budgets", r"atlaslog-budget-grp04"),
]


def is_console(url):
    parsed = urlsplit(url)
    host = parsed.hostname or ""
    return parsed.scheme == "https" and (
        host == "console.aws.amazon.com" or host.endswith(".console.aws.amazon.com"))


def recipient_status(profile, account):
    base = ["aws", "--profile", profile, "--region", "us-east-1", "--no-cli-pager",
            "--cli-connect-timeout", "10", "--cli-read-timeout", "20"]
    env = dict(os.environ, AWS_PAGER="", AWS_MAX_ATTEMPTS="1")
    notification = {"NotificationType": "ACTUAL", "ComparisonOperator": "GREATER_THAN",
                    "Threshold": 100, "ThresholdType": "PERCENTAGE"}
    try:
        command = base + ["budgets", "describe-subscribers-for-notification", "--account-id", account,
                          "--budget-name", "atlaslog-budget-grp04", "--notification",
                          json.dumps(notification), "--output", "json"]
        subscriptions = subprocess.run(command, capture_output=True, text=True, timeout=60, env=env)
        contacts = subprocess.run(base + ["notificationscontacts", "list-email-contacts", "--output", "json"],
                                  capture_output=True, text=True, timeout=60, env=env)
        if subscriptions.returncode or contacts.returncode:
            return {"status": "unavailable"}
        addresses = [item["Address"] for item in json.loads(subscriptions.stdout).get("Subscribers", [])
                     if item.get("SubscriptionType") == "EMAIL"]
        records = json.loads(contacts.stdout).get("emailContacts", [])
        statuses = []
        for address in addresses:
            matches = [record for record in records if record.get("address", "").lower() == address.lower()]
            statuses.append({"address": "<EMAIL>", "status": matches[0].get("status", "unknown")
                             if matches else "not_found"})
        return {"status": "read", "recipients": statuses,
                "delivery": "Email receipt has not been verified by this read-only check."}
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError):
        return {"status": "unavailable"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--section", choices=["account", "s3"], default="account")
    args = parser.parse_args()
    os.umask(0o077)
    brave = shutil.which("brave-browser") or shutil.which("brave-browser-stable")
    if not brave:
        raise SystemExit("Brave was not found on this host.")
    result = subprocess.run(
        ["aws", "--profile", args.profile, "--region", "eu-west-3", "--no-cli-pager",
         "sts", "get-caller-identity", "--output", "json"],
        capture_output=True, text=True, timeout=60,
        env=dict(os.environ, AWS_PAGER="", AWS_MAX_ATTEMPTS="1"))
    if result.returncode:
        raise SystemExit("The AWS profile could not be verified. Renew its login before capturing.")
    identity = json.loads(result.stdout)
    if not identity.get("Arn", "").endswith(":user/anouar.mohamed"):
        raise SystemExit("Expected the anouar.mohamed IAM user. Check the selected profile.")

    profile = Path.home() / ".local" / "state" / "atlaslog" / "brave-console"
    profile.mkdir(parents=True, mode=0o700, exist_ok=True)
    profile.chmod(0o700)

    from playwright.sync_api import sync_playwright
    root = Path(__file__).resolve().parents[1]
    targets = [(name, url, expected, None) for name, url, expected in PAGES]
    if args.section == "s3":
        resources = json.loads((root/"cloud/resources.json").read_text())
        targets = []
        for role in ["documents", "backup"]:
            bucket = resources["buckets"][role]
            if bucket.get("status") != "verified":
                raise SystemExit(f"Bucket settings for {role} have not been verified.")
            for suffix, tab, heading in [
                ("versioning", "properties", "Bucket Versioning"),
                ("encryption", "properties", "Default encryption"),
                ("access", "permissions", "Block public access"),
                ("policy", "permissions", "Bucket policy"),
            ]:
                url = f"https://s3.console.aws.amazon.com/s3/buckets/{bucket['name']}?region=eu-west-3&tab={tab}"
                targets.append((f"{role}-{suffix}", url, heading, heading))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    destination = root / "screenshots" / "aws" / stamp
    destination.mkdir(parents=True, mode=0o700)
    manifest = {"captured_at_utc": stamp, "section": args.section, "status": "pending", "pages": [],
                "source": "AWS Console displayed in local Brave",
                "review": "Review the actual images before adding them to evidence."}
    failure = None
    try:
        with sync_playwright() as playwright:
            context = playwright.chromium.launch_persistent_context(
                user_data_dir=str(profile), executable_path=brave, headless=False,
                chromium_sandbox=True, locale="en-US",
                viewport={"width": 1440, "height": 1000}, device_scale_factor=1,
                ignore_default_args=["--password-store=basic", "--use-mock-keychain"],
                timeout=30000)
            page = context.pages[0] if context.pages else context.new_page()
            try:
                page.goto(PAGES[0][1], wait_until="domcontentloaded", timeout=60000)
            except Exception:
                print("Finish opening AWS in the Brave window.")
            signed_in = False
            try:
                page.wait_for_function(
                    "value => document.body.innerText.includes(value.account) && document.body.innerText.includes('anouar.mohamed')",
                    arg={"account": identity["Account"]}, timeout=10000)
                signed_in = is_console(page.url)
            except Exception:
                pass
            if not signed_in:
                print(f"Sign into account ending {identity['Account'][-4:]} as anouar.mohamed.")
                print("Complete sign-in and MFA in the separate Brave window.")
                input("When the console is loaded, press Enter here. ")
                page.goto(PAGES[0][1], wait_until="domcontentloaded", timeout=60000)
                page.wait_for_function(
                    "value => document.body.innerText.includes(value.account) && document.body.innerText.includes('anouar.mohamed')",
                    arg={"account": identity["Account"]}, timeout=45000)
            for name, url, expected, focus in targets:
                print(f"Opening {name}", flush=True)
                manifest["current_page"] = name
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                if not is_console(page.url):
                    raise RuntimeError(f"{name} returned to a sign-in page. Capture stopped.")
                page.wait_for_function(
                    "pattern => new RegExp(pattern, 'i').test(document.body.innerText)",
                    arg=expected, timeout=45000)
                if page.locator('input[type="password"]:visible').count():
                    raise RuntimeError("A password form is visible. Capture stopped.")
                if focus:
                    heading = page.get_by_role("heading", name=re.compile(re.escape(focus), re.I)).first
                    heading.wait_for(state="visible", timeout=30000)
                    heading.evaluate("element => element.scrollIntoView({block: 'center'})")
                page.wait_for_timeout(1800)
                output = destination / f"{name}.png"
                page.evaluate("() => document.fonts.ready.then(() => true)")
                page.evaluate(PRIVACY_JS)
                page.wait_for_timeout(400)
                visible = page.locator("body").inner_text()
                values = page.locator("input, textarea").evaluate_all("items => items.map(item => item.value).join('\\n')")
                sensitive = r"(?<!\d)\d{4}[- ]?\d{4}[- ]?\d{4}(?!\d)|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
                if re.search(sensitive, visible + "\n" + values):
                    raise RuntimeError("Sensitive account text remains visible. Capture stopped.")
                page.screenshot(path=str(output), full_page=False)
                manifest["pages"].append({"name": name, "file": str(output.relative_to(root)),
                                           "page": url, "status": "captured_pending_review",
                                           "masked": ["account identifiers", "email addresses"]})
                print(f"Saved {output.name}")
            manifest["status"] = "captured_pending_review"
            context.close()
    except Exception as exc:
        # Browser exceptions can contain redirect URLs. Keep those out of logs.
        failure = type(exc).__name__
        manifest["status"] = "incomplete"
        manifest["error_type"] = failure
    if args.section == "account":
        manifest["budget_email_verification"] = recipient_status(args.profile, identity["Account"])
    (destination / "manifest.json").write_text(json.dumps(redact(manifest), indent=2) + "\n")
    print(f"Captures and manifest saved under {destination}")
    if failure:
        raise SystemExit(f"Capture stopped with {failure}. Existing images need review; completion is not confirmed.")
    print(f"{len(manifest['pages'])} page captures saved for review. No AWS configuration was changed by this command.")


if __name__ == "__main__":
    main()
