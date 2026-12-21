#!/usr/bin/env bash
set -euo pipefail
umask 077
mountpoint -q /var/lib/postgresql || { echo "Volume PostgreSQL absent" >&2; exit 1; }
[[ "$(findmnt -n -o SOURCE -M /var/lib/postgresql)" -ef /dev/mapper/pgdata ]]
set -a
source /etc/restic/env
set +a

target=$(mktemp -d /var/lib/postgresql/restore-XXXXXXXX)
restic -r "$REPO_S3" restore latest --host atl-db-GRP04 --tag atlasapp --target "$target"
mapfile -t dumps < <(find "$target" -type f -name 'atlasapp-*.dump')
[[ ${#dumps[@]} == 1 ]] || exit 1
cd "$(dirname "${dumps[0]}")"
dump=$(basename "${dumps[0]}")
sha256sum --check "$dump.sha256"
cd /
db=atlasapp_restore_$(date +%s)
echo "Base de contrôle $db, fichiers $target"
sudo -u postgres createdb "$db"
sudo -u postgres pg_restore --exit-on-error --single-transaction -d "$db" < "${dumps[0]}"
query="SELECT (SELECT count(*) FROM app_user), count(*), md5(string_agg(customer::text, '' ORDER BY id)) FROM customer"
original=$(sudo -u postgres psql -XAt -v ON_ERROR_STOP=1 -d atlasapp -c "$query")
restored=$(sudo -u postgres psql -XAt -v ON_ERROR_STOP=1 -d "$db" -c "$query")
echo "atlasapp $original"
echo "$db $restored"
[[ "$original" == "$restored" ]]
