#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: ./scripts/test-webhook.sh <WEBHOOK_URL>"
  exit 1
fi

curl -X POST "$1" \
  -H "Content-Type: application/json" \
  --data @sample-alerts/crashloop-alert.json
