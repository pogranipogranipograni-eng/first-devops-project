#!/usr/bin/env bash
# Usage: ./migrate.sh PASSWORD
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "usage: $0 PASSWORD" >&2
  exit 1
fi

cd "$(dirname "$0")"

docker run --rm --network host \
  -v "./db/migration:/flyway/sql" \
  flyway/flyway \
  -url=jdbc:postgresql://127.0.0.1:5432/blog \
  -user=blog_app \
  -password="$1" \
  migrate
