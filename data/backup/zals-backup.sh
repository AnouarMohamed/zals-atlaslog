#!/usr/bin/env bash
set -euo pipefail
umask 077
mountpoint -q /var/lib/postgresql || { echo "Volume PostgreSQL absent" >&2; exit 1; }
[[ "$(findmnt -n -o SOURCE -M /var/lib/postgresql)" -ef /dev/mapper/pgdata ]]
set -a
source /etc/restic/env
set +a

mountpoint -q /srv/backup || { echo "Support local absent" >&2; exit 1; }
if [[ -n ${REPO_IMMUTABLE:-} ]]; then
    [[ "$REPO_IMMUTABLE" == s3:* && "$REPO_IMMUTABLE" != "$REPO_S3" && "$REPO_IMMUTABLE" != "$REPO_LOCAL" ]] || exit 1
fi
exec 9>/run/zals-backup.lock
flock -n 9
dir=/var/lib/postgresql/dumps
install -d -o postgres -g postgres -m 700 "$dir"
cd "$dir"
dump="atlasapp-$(date -u +%Y%m%d-%H%M%S).dump"
sudo -u postgres pg_dump -Fc -d atlasapp -f "$dump"
sha256sum "$dump" > "$dump.sha256"
for repo in "$REPO_LOCAL" "$REPO_S3"; do
    restic -r "$repo" backup "$dump" "$dump.sha256" --tag atlasapp --host atl-db-GRP04
    restic -r "$repo" check
done
if [[ -n ${REPO_IMMUTABLE:-} ]]; then
    restic -r "$REPO_IMMUTABLE" backup "$dump" "$dump.sha256" --tag atlasapp --host atl-db-GRP04
    restic -r "$REPO_IMMUTABLE" check
fi
for repo in "$REPO_LOCAL" "$REPO_S3"; do
    restic -r "$repo" forget --host atl-db-GRP04 --tag atlasapp --group-by host,tags --keep-daily 7 --keep-weekly 4 --prune
done
shopt -s nullglob
files=(atlasapp-????????-??????.dump)
for ((i=0; i<${#files[@]}-3; i++)); do
    rm -- "${files[i]}" "${files[i]}.sha256"
done
