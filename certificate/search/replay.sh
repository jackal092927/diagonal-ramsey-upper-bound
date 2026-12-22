#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
out=${1:?Supply an unused output directory}
mkdir "$out"
py=${PYTHON:-python3}
"${CXX:-c++}" -std=c++17 -O3 -shared -pthread -fPIC cover.cpp -o "$out/cover.so"
gzip -dc best.json.gz > "$out/best.json"
start="$out/best.json"
for step in first mesh standard final; do
  "$py" -IB replay.py ../DATA "$out/$step" "$step" "$start" "$out/cover.so"
  start="$out/$step/curve.json"
done
cp ../{verify.py,crosscheck.py,exact.py,bounds.py,sources.json} "$out/final/"
if cmp "$out/final/curve.json" ../curve.json && cmp "$out/final/offers.json" ../offers.json; then
    echo "Same certificate, byte for byte"
else
    echo "A different point was selected. Verify independently before use."
    exit 1
fi
