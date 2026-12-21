#!/usr/bin/env bash
set -euo pipefail
sshd -t
visudo -c
sshd -T | grep -E '^(permitrootlogin|passwordauthentication|allowgroups|authenticationmethods|banner|maxauthtries) '
systemctl list-unit-files --type=service --state=enabled --no-pager
ss -lntup
lynis audit system --quick
grep '^hardening_index=' /var/log/lynis-report.dat
