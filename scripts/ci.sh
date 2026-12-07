#!/usr/bin/env bash
# Local CI for the central layer routing catalog.
set -euo pipefail
cd "$(dirname "$0")/.."

python3 scripts/validate.py
python3 -m json.tool index.json >/dev/null
