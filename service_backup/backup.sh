#!/bin/bash
set -euo pipefail

export BORG_PASSPHRASE="${BORG_PASSPHRASE:?BORG_PASSPHRASE is required}"
export PGPASSWORD="${POSTGRES_PASSWORD:?POSTGRES_PASSWORD is required}"

REPO="/backup/repo"
TMP_DIR="/tmp/pgbackup"
ARCHIVE_NAME="$(date +%Y-%m-%d_%H-%M-%S)"

echo "Waiting for PostgreSQL..."
until pg_isready -h "$POSTGRES_HOST" -U "$POSTGRES_USER" -d "$POSTGRES_DB"; do
  sleep 2
done

echo "PostgreSQL ready"
echo "Running first backup..."

mkdir -p "$TMP_DIR"
mkdir -p /backup
rm -f "$TMP_DIR/db.sql"

pg_dump \
  -h "$POSTGRES_HOST" \
  -U "$POSTGRES_USER" \
  -d "$POSTGRES_DB" \
  > "$TMP_DIR/db.sql"

if [ ! -f "$REPO/config" ]; then
  echo "Initializing Borg repository..."
  borg init --encryption=repokey "$REPO"
fi

borg create \
  --compression lz4 \
  --stats \
  "$REPO::$ARCHIVE_NAME" \
  "$TMP_DIR"

echo "Backup completed"
echo "Available archives:"
borg list "$REPO"