#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPORT_DIR="${ROOT_DIR}/reports"

mkdir -p "${REPORT_DIR}"

python3 "${ROOT_DIR}/scripts/seed_test_users.py" \
  --input "${ROOT_DIR}/data/users.sample.csv" \
  --dry-run \
  --output "${REPORT_DIR}/seed-dry-run-report.json"

python3 -m pytest "${ROOT_DIR}/tests" \
  --junitxml="${REPORT_DIR}/junit-functional.xml"

if command -v k6 >/dev/null 2>&1; then
  k6 run \
    --summary-export "${REPORT_DIR}/k6-summary.json" \
    "${ROOT_DIR}/performance/critical_api_load.js"
else
  echo "SKIP: k6 is not installed"
fi
