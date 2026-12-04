#!/usr/bin/env bash
set -euo pipefail
BASE_URL="${1:?usage: check_deployment.sh http://host:port}"
fail=0
check() {
  local path="$1" expected="$2"
  local body
  body="$(mktemp)"
  code="$(curl -fsS -m 10 -o "$body" -w '%{http_code}' "${BASE_URL}${path}" || true)"
  if [[ "$code" != "200" ]] || ! grep -q "$expected" "$body"; then
    echo "FAIL ${path} (HTTP ${code}, expected ${expected})"
    fail=1
  else
    echo "OK   ${path} (HTTP 200, contains ${expected})"
  fi
  rm -f "$body"
}
check "/api/health" '"full_count":37'
check "/api/qa" '"optimized":37'
check "/qa" "Instance metrics"
check "/dashboard" "Analytics dashboard"
check "/scenario-lab" "Scenario Lab"
check "/tsa/tsa-22" "Okanagan"
check "/" "All 37 TSAs"
exit "$fail"
