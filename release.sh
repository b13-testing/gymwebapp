#!/usr/bin/env bash
set -euo pipefail
new=${1:?image required}
[[ "$new" =~ ^ghcr\.io/[a-z0-9._/-]+:[a-f0-9]{40}$ ]] || exit 2
old=$(cat .deployed-image 2>/dev/null || true)
export APP_IMAGE="$new"
docker compose -f compose.production.yaml pull
if docker compose -f compose.production.yaml up -d --wait --wait-timeout 120; then
  printf '%s\n' "$new" > .deployed-image
else
  if [[ -n "$old" ]]; then
    export APP_IMAGE="$old"
    docker compose -f compose.production.yaml up -d --wait --wait-timeout 120
  fi
  exit 1
fi
