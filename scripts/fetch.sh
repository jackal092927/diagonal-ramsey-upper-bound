#!/usr/bin/env bash
# Fetch Swarm Math and Grenfell's pooled-price project at the pinned commits into upstream/.
# Both are checked against their own SHA256SUMS manifests, whose digests are pinned here.
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/pins.env
sha256() { if command -v sha256sum >/dev/null; then sha256sum "$@"; else shasum -a 256 "$@"; fi; }
fetch() {
  local dir=upstream/$1 url=$2 rev=$3
  if [[ ! -d $dir/.git ]]; then
    mkdir -p "$dir"
    git -C "$dir" init -q
    git -C "$dir" remote add origin "$url"
  fi
  if [[ "$(git -C "$dir" rev-parse -q --verify HEAD || true)" != "$rev" ]]; then
    git -C "$dir" fetch -q --depth 1 origin "$rev"
    git -C "$dir" -c advice.detachedHead=false checkout -q --detach FETCH_HEAD
  fi
  test "$(git -C "$dir" rev-parse HEAD)" = "$rev"
  git -C "$dir" diff --quiet HEAD -- || { echo "$dir has local changes" >&2; exit 1; }
}
fetch swarm-math "$SWARM_MATH_URL" "$SWARM_MATH_COMMIT"
fetch ramsey-pooled-prices "$POOLED_PRICES_URL" "$POOLED_PRICES_COMMIT"
sha256 -c scripts/pins.sha256
(cd "upstream/swarm-math/$SWARM_MATH_DIR" && sha256 -c --quiet SHA256SUMS)
(cd upstream/ramsey-pooled-prices && sha256 -c --quiet SHA256SUMS)
echo "Upstream sources match the pinned commits and manifests."
