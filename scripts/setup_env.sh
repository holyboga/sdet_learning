#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

mkdir -p "${ROOT_DIR}/reports"

docker compose \
  -f "${ROOT_DIR}/docker-compose.test.yml" \
  up -d postgres queue

echo "Test dependencies are running"
