#!/usr/bin/env bash
set -euo pipefail
source_device=$(findmnt -n -o SOURCE -M /var/lib/postgresql)
[[ "$source_device" -ef /dev/mapper/pgdata ]]
export LC_ALL=C
info=$(cryptsetup status pgdata)
device=$(awk '$1=="device:" {print $2}' <<< "$info")
[[ -b "$device" ]]
cryptsetup isLuks --type luks2 "$device"
metadata=$(cryptsetup luksDump "$device")
awk '/^Version:|^  [0-9]+: luks2|Cipher:|PBKDF:/ {print}
     /^  [0-9]+: luks2/ {slots++}
     END {exit (slots < 2)}' <<< "$metadata"
