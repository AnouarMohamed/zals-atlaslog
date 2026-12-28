#!/usr/bin/env bash
# ZALS P3-S3: make a PostgreSQL dump and back it up to the USB and S3 Restic repositories.
set -euo pipefail

set -a
# shellcheck disable=SC1091
. /etc/restic/env
set +a

: "${RESTIC_PASSWORD_FILE:?RESTIC_PASSWORD_FILE is required}"
: "${REPO_LOCAL:?REPO_LOCAL is required}"
: "${REPO_S3:?REPO_S3 is required}"

readonly BACKUP_MOUNT=/srv/backup
readonly EXPECTED_USB_UUID=7838-73F7
readonly DUMP_DIR=/var/lib/postgresql/dumps
readonly DB_NAME=atlasapp
readonly DB_HOST=atl-db-GRP04

mountpoint -q "$BACKUP_MOUNT" || {
  echo "Backup USB is not mounted at $BACKUP_MOUNT" >&2
  exit 1
}
actual_uuid=$(findmnt -n -o UUID --target "$BACKUP_MOUNT")
[[ ${actual_uuid^^} == "$EXPECTED_USB_UUID" ]] || {
  echo "Unexpected filesystem mounted at $BACKUP_MOUNT (UUID: $actual_uuid)" >&2
  exit 1
}
[[ $REPO_LOCAL == "$BACKUP_MOUNT/restic" ]] || {
  echo "REPO_LOCAL must be $BACKUP_MOUNT/restic" >&2
  exit 1
}

install -d -o postgres -g postgres -m 0700 "$DUMP_DIR"
stamp=$(date -u +%Y%m%d-%H%M%S)
dump="$DUMP_DIR/atlasapp-$stamp.dump"
checksum="${dump%.dump}.sha256"

runuser -u postgres -- pg_dump -Fc -d "$DB_NAME" -f "$dump"
sha256sum "$dump" > "$checksum"

for repo in "$REPO_LOCAL" "$REPO_S3"; do
  restic -r "$repo" backup "$DUMP_DIR" --tag atlasapp --host "$DB_HOST"
  restic -r "$repo" forget --tag atlasapp --keep-daily 7 --keep-weekly 4 --prune
  restic -r "$repo" check
done

mapfile -t old_dumps < <(ls -1t "$DUMP_DIR"/atlasapp-*.dump 2>/dev/null | tail -n +4 || true)
for old_dump in "${old_dumps[@]}"; do
  rm -f -- "$old_dump" "${old_dump%.dump}.sha256"
done

logger -t zals-backup "Backup completed for local USB and S3 Restic repositories"
