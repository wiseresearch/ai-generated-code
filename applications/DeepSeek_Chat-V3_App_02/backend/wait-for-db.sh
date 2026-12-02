#!/bin/bash
set -e

host="$1"
port="$2"
shift 2
cmd="$@"

export PGPASSWORD=clinique_password

echo "Waiting for PostgreSQL..."

for i in {1..30}; do
  if psql -h "$host" -p "$port" -U clinique_user -d clinique_db -c "SELECT 1" >/dev/null 2>&1; then
    echo "PostgreSQL is ready!"
    exec $cmd
  fi
  echo "Waiting... ($i/30)"
  sleep 2
done

echo "PostgreSQL not ready after 60 seconds"
exit 1
