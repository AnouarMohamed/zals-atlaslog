#!/usr/bin/env bash
# Ubuntu 24.04 / atl-cli-GRP04 ONLY. Default: read-only inspection.
# See finish-client.md before use. Never use this on either offline CA.
set -Eeuo pipefail
umask 077
mode=${1:---inspect}
case "$mode" in
  --help) echo 'Usage: sudo bash finish-client.sh [--inspect|--apply|--collect|--audit]'; exit 0 ;;
  --inspect|--apply|--collect|--audit) ;;
  *) echo 'Unknown option. Use --help.' >&2; exit 2 ;;
esac
[[ $# -le 1 ]] || { echo 'Only one mode is accepted.' >&2; exit 2; }
die() { echo "STOP: $*" >&2; false; }
[[ $(hostname -s) == atl-cli-GRP04 ]] || die 'This script is only for atl-cli-GRP04.'
# shellcheck disable=SC1091
source /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 ]] || die 'Ubuntu 24.04 required.'
[[ $(uname -m) == x86_64 ]] || die 'The audit syscall rule targets x86_64.'
[[ $EUID == 0 ]] || die 'Run with sudo inside the Ubuntu client.'
id anouar >/dev/null
id -nG anouar | tr ' ' '\n' | grep -qx zals-admins || die 'anouar must already belong to zals-admins.'
[[ -s /home/anouar/.ssh/authorized_keys ]] || die 'A tested authorized key must already exist.'

packages=(auditd audispd-plugins libpam-pwquality apt-listchanges needrestart
          debsums acct sysstat rkhunter apt-show-versions)
ssh_file=/etc/ssh/sshd_config.d/00-atlaslog.conf
sysctl_file=/etc/sysctl.d/99-atlaslog-client.conf
module_file=/etc/modprobe.d/99-atlaslog-client.conf
extra_audit=/etc/audit/rules.d/90-atlaslog-client.rules
managed=(etc/nftables.conf etc/ssh/sshd_config.d/00-atlaslog.conf
         etc/sudoers.d/10-zals etc/audit/rules.d/50-atlaslog.rules
         etc/audit/rules.d/90-atlaslog-client.rules
         etc/security/pwquality.conf.d/99-atlaslog.conf
         etc/security/limits.d/99-atlaslog.conf etc/default/debsums
         etc/default/sysstat etc/login.defs etc/hosts etc/issue etc/issue.net
         etc/sysctl.d/99-atlaslog-client.conf etc/modprobe.d/99-atlaslog-client.conf)

if [[ $mode == --inspect ]]; then
  date -Is; hostname; id anouar
  dpkg-query -W -f='${Package} ${Status} ${Version}\n' "${packages[@]}" || true
  /usr/sbin/sshd -T | grep -E '^(permitrootlogin|passwordauthentication|authenticationmethods|allowgroups|clientaliveinterval|clientalivecountmax|banner) '
  sysctl net.ipv4.ip_forward net.ipv4.conf.all.rp_filter kernel.kptr_restrict kernel.yama.ptrace_scope
  grep -E '^(UMASK|PASS_MAX_DAYS|PASS_MIN_DAYS|PASS_WARN_AGE)' /etc/login.defs
  systemctl is-active auditd acct sysstat || true
  echo 'Inspection only. No changes made.'
  exit 0
fi

state_root=/var/lib/atlaslog-hardening
install -d -m 700 "$state_root"
run_dir=$(mktemp -d "$state_root/$(date -u +%Y%m%dT%H%M%SZ)-XXXXXX")
ssh_pending=0
on_error() {
  local status=$?
  trap - ERR
  if [[ $ssh_pending == 1 && -f $run_dir/ssh-before.conf ]]; then
    cp -p "$run_dir/ssh-before.conf" "$ssh_file"
    /usr/sbin/sshd -t && systemctl reload ssh || true
    echo 'Previous SSH file restored.' >&2
  fi
  echo "Stopped (code $status). Work already completed is retained. Details: $run_dir" >&2
  exit "$status"
}
trap on_error ERR
exec > >(tee "$run_dir/run.log") 2>&1
printf '%s\n' "$mode" > "$run_dir/mode.txt"
date -Is
hostname

if [[ $mode == --apply ]]; then
  [[ -f $ssh_file && ! -L $ssh_file ]] || die 'Expected regular SSH drop-in is missing.'
  /usr/sbin/sshd -t
  visudo -c
  [[ $(df --output=avail -B1 / | tail -1) -ge 2147483648 ]] || die 'At least 2 GiB free on / required.'
  auditctl -s | grep -q '^enabled 2$' && die 'Audit rules are immutable; inspect before applying.'
  present=()
  for path in "${managed[@]}"; do
    [[ ! -L /$path ]] || die "Unexpected symlink: /$path"
    if [[ -f /$path ]]; then present+=("$path"); else echo "$path" >> "$run_dir/previously-absent.txt"; fi
  done
  tar -czpf "$run_dir/config-before.tar.gz" -C / -- "${present[@]}"
  sysctl -a 2>/dev/null > "$run_dir/sysctl-before.txt"

  echo '1. Install the remaining audit/accounting tools from Ubuntu repositories.'
  apt-get -o DPkg::Lock::Timeout=60 update
  DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=l \
    apt-get -o DPkg::Lock::Timeout=60 install -y --no-install-recommends "${packages[@]}"

  echo '2. Persistent kernel settings; keep IPv6 and the current firewall/routes.'
  cat > "$sysctl_file" <<'EOF'
# Client preparation. No forwarding; loose reverse-path validation for WireGuard.
net.ipv4.ip_forward = 0
net.ipv4.conf.all.accept_redirects = 0
net.ipv4.conf.default.accept_redirects = 0
net.ipv4.conf.all.secure_redirects = 0
net.ipv4.conf.default.secure_redirects = 0
net.ipv4.conf.all.send_redirects = 0
net.ipv4.conf.default.send_redirects = 0
net.ipv4.conf.all.accept_source_route = 0
net.ipv4.conf.default.accept_source_route = 0
net.ipv4.conf.all.log_martians = 1
net.ipv4.conf.default.log_martians = 1
net.ipv4.conf.all.rp_filter = 2
net.ipv4.conf.default.rp_filter = 2
net.ipv4.icmp_echo_ignore_broadcasts = 1
net.ipv4.icmp_ignore_bogus_error_responses = 1
net.ipv4.tcp_syncookies = 1
kernel.kptr_restrict = 2
kernel.dmesg_restrict = 1
kernel.sysrq = 0
kernel.yama.ptrace_scope = 1
fs.suid_dumpable = 0
fs.protected_hardlinks = 1
fs.protected_symlinks = 1
fs.protected_fifos = 2
fs.protected_regular = 2
EOF
  # Do not lower an already stricter kernel pointer/ptrace setting.
  for spec in 'kernel.kptr_restrict 2' 'kernel.yama.ptrace_scope 1'; do
    read -r key wanted <<< "$spec"
    current=$(sysctl -n "$key")
    if (( current > wanted )); then
      sed -i "s/^$key = .*/$key = $current/" "$sysctl_file"
    fi
  done
  sysctl -p "$sysctl_file"

  echo '3. Future-account defaults and password quality; no existing account expiry changes.'
  python3 - <<'PY'
from pathlib import Path
import re
p=Path('/etc/login.defs')
s=p.read_text()
for key,value in {'UMASK':'027','PASS_MAX_DAYS':'90','PASS_MIN_DAYS':'1','PASS_WARN_AGE':'14'}.items():
    s,n=re.subn(r'^'+key+r'\s+[^\n]*',key+'\t'+value,s,flags=re.M)
    if n!=1: raise SystemExit('Expected one setting for '+key)
p.write_text(s)
p=Path('/etc/security/pwquality.conf.d/99-atlaslog.conf')
s=p.read_text()
if not re.search(r'^minlen\s*=\s*14\s*$',s,re.M): raise SystemExit('Unexpected password-quality file')
s=re.sub(r'^minclass\s*=.*\n?','',s,flags=re.M).rstrip()+'\nminclass = 3\n'
p.write_text(s)
p=Path('/etc/default/sysstat')
s=p.read_text()
s,n=re.subn(r'^\s*ENABLED=.*$', 'ENABLED="true"',s,flags=re.M)
if not n:s+='\nENABLED="true"\n'
p.write_text(s)
PY
  systemctl enable --now acct.service sysstat.service
  for timer in sysstat-collect.timer sysstat-summary.timer; do
    if [[ $(systemctl show -p LoadState --value "$timer") == loaded ]]; then
      systemctl enable --now "$timer"
    fi
  done

  echo '4. Audit privileged commands and changes to sudo log/firewall policy.'
  cat > "$extra_audit" <<'EOF'
-w /var/log/sudo.log -p wa -k sudo_log
-w /etc/nftables.conf -p wa -k firewall_config
-a always,exit -F arch=b64 -S execve -F euid=0 -F auid>=1000 -F auid!=unset -k exec-root
EOF
  chmod 640 "$extra_audit"
  augenrules --load

  echo '5. Restrict future loading of unused network protocols/filesystems; unload nothing.'
  cat > "$module_file" <<'EOF'
install cramfs /bin/false
install freevxfs /bin/false
install hfs /bin/false
install hfsplus /bin/false
install dccp /bin/false
install sctp /bin/false
install rds /bin/false
install tipc /bin/false
EOF

  echo '6. Authorized-use banners without the OS version.'
  cat > /etc/issue.net <<'EOF'
AtlasLog GRP04 - Authorized access only.
Activity may be logged and monitored.
EOF
  cp /etc/issue.net /etc/issue

  echo '7. Complete the SSH policy, preserving the port and current NAT access.'
  cp -p "$ssh_file" "$run_dir/ssh-before.conf"
  ssh_pending=1
  cat > "$ssh_file" <<'EOF'
PermitRootLogin no
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
AuthenticationMethods publickey
PermitEmptyPasswords no
AllowGroups zals-admins
MaxAuthTries 3
LoginGraceTime 30
MaxSessions 2
ClientAliveInterval 300
ClientAliveCountMax 2
TCPKeepAlive no
X11Forwarding no
AllowTcpForwarding no
AllowAgentForwarding no
PermitTunnel no
Banner /etc/issue.net
LogLevel VERBOSE
EOF
  chmod 640 "$ssh_file"
  /usr/sbin/sshd -t
  /usr/sbin/sshd -T -C user=anouar,host=morgoth,addr=192.168.122.1,laddr=192.168.122.99,lport=22 > "$run_dir/ssh-effective.txt"
  for setting in 'permitrootlogin no' 'passwordauthentication no' 'kbdinteractiveauthentication no' \
                 'pubkeyauthentication yes' 'authenticationmethods publickey' 'allowgroups zals-admins'; do
    grep -Fxq "$setting" "$run_dir/ssh-effective.txt" || die "Unexpected effective SSH setting: $setting"
  done
  systemctl reload ssh
  ssh_pending=0
  echo 'Changes applied. Keep this session open and test a NEW key-only SSH connection from Fedora.'
  echo 'No reboot and no Lynis scan have been performed. Run --audit after the new connection succeeds.'
fi

if [[ $mode == --audit ]]; then
  [[ -x /opt/lynis/lynis ]] || die 'Expected installed Lynis under /opt/lynis.'
  # Preserve the previous report before Lynis replaces its working files.
  for name in lynis.log lynis-report.dat; do
    [[ ! -f /var/log/$name ]] || cp -p "/var/log/$name" "$run_dir/previous-$name"
  done
  (cd /opt/lynis && ./lynis audit system --quick --no-colors) 2>&1 | tee "$run_dir/lynis-after.txt"
  cp /var/log/lynis-report.dat "$run_dir/lynis-report-after.dat"
  grep -E '^(hardening_index|warning\[\])=' /var/log/lynis-report.dat || true
fi

echo 'Collecting verification output; private keys and password databases are excluded.'
{ date -Is; hostname; uname -r; id anouar; } > "$run_dir/identity.txt"
{ /usr/sbin/sshd -T; visudo -c; getent group zals-admins sudo; } > "$run_dir/access.txt" 2>&1
{ nft list ruleset; iptables -S; } > "$run_dir/firewall.txt" 2>&1
{ auditctl -s; auditctl -l; } > "$run_dir/audit.txt" 2>&1
{ ss -tlnp; ss -ulnp; systemctl --type=service --state=running --no-pager;
  systemctl list-unit-files --type=service --state=enabled --no-pager;
  systemctl list-timers --all --no-pager;
} > "$run_dir/services.txt" 2>&1
dpkg-query -W -f='${Package} ${Status} ${Version}\n' "${packages[@]}" > "$run_dir/packages.txt" 2>&1 || true
{
  sysctl net.ipv4.ip_forward net.ipv4.conf.all.rp_filter kernel.kptr_restrict kernel.yama.ptrace_scope fs.suid_dumpable
  grep -E '^(UMASK|PASS_MAX_DAYS|PASS_MIN_DAYS|PASS_WARN_AGE)' /etc/login.defs
  postconf inet_interfaces smtpd_banner
} > "$run_dir/settings.txt" 2>&1
install -d -m 700 "$run_dir/config"
for path in "${managed[@]}"; do
  if [[ -f /$path && ! -L /$path ]]; then
    install -D -m 600 "/$path" "$run_dir/config/$path"
  fi
done
# Never export config-before.tar.gz, sysctl-before.txt or arbitrary files from /etc.
export_files=(identity.txt access.txt firewall.txt audit.txt services.txt packages.txt settings.txt mode.txt config)
if [[ $mode == --audit ]]; then export_files+=(lynis-after.txt lynis-report-after.dat); fi
archive=$(mktemp /tmp/atlaslog-client-evidence.XXXXXX.tar.gz)
tar -czf "$archive" -C "$run_dir" -- "${export_files[@]}"
chown anouar:"$(id -gn anouar)" "$archive"
chmod 600 "$archive"
mv -fT "$archive" /tmp/atlaslog-client-evidence.tar.gz
echo 'Export for Fedora: /tmp/atlaslog-client-evidence.tar.gz'
echo "Root-only run details and any pre-change backup: $run_dir"
echo 'VPN integration and the final reviewer acceptance remain pending.'
