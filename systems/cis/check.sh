#!/usr/bin/env bash
set -uo pipefail
export LC_ALL=C
[[ $EUID == 0 ]] || exit 1
hostname
date -Is
printf "\n[%02d]\n" 1
modprobe -n -v cramfs 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 2
modprobe -n -v usb-storage 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 3
findmnt -n /tmp 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 4
grep -c apparmor=1 /proc/cmdline ; aa-enabled 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 5
aa-status 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 6
sysctl fs.suid_dumpable ; grep "hard core" /etc/security/limits.d/* 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 7
sysctl kernel.randomize_va_space 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 8
chronyc sources 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 9
dpkg -s avahi-daemon 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 10
dpkg -s cups 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 11
sysctl net.ipv4.ip_forward 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 12
sysctl net.ipv4.conf.all.accept_redirects 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 13
sysctl net.ipv4.conf.all.accept_source_route 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 14
sysctl net.ipv4.conf.all.log_martians 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 15
sysctl net.ipv4.tcp_syncookies 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 16
nft list chain inet filter input 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 17
systemctl is-enabled auditd ; systemctl is-active auditd ; auditctl -l 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 18
grep -r use_pty /etc/sudoers.d/ 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 19
grep -r logfile /etc/sudoers.d/ 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 20
sshd -T | grep permitrootlogin 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 21
sshd -T | grep maxauthtries 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 22
sshd -T | grep banner 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 23
grep ^PASS_MAX_DAYS /etc/login.defs 2>&1
printf "code=%s\n" "$?"
printf "\n[%02d]\n" 24
stat -c "%a %U %G" /etc/shadow 2>&1
printf "code=%s\n" "$?"
