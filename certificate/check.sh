#!/bin/bash
# Exact checks of the finite certificate. Run certificate/assemble.py first.
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -f offers.json || ! -d DATA ]]; then
  echo "Run: bash scripts/fetch.sh && python3 -IB certificate/assemble.py upstream (from the repository root)" >&2
  exit 1
fi
py=${PYTHON:-python3}
"$py" -IB bounds.py
"$py" -IB verify.py --sources DATA "$@"
"$py" -IB crosscheck.py DATA
"$py" -IB exact.py .
