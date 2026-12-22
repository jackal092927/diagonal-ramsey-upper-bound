#!/usr/bin/env bash
# Rebuild and check the proof from public sources.
#   scripts/build.sh            all stages
#   scripts/build.sh upstream   fetch, mathlib cache, upstream Swarm Math modules
#   scripts/build.sh generate   regenerate the certificate modules and compare digests
#   scripts/build.sh lean       compile Grenfell's revision 3 and this proof, then audit axioms
# JOBS sets the number of parallel upstream compiles (default: half the cores).
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT=$PWD
source scripts/pins.env
export PATH="$HOME/.elan/bin:$PATH"
JOBS=${JOBS:-$(( ( $(getconf _NPROCESSORS_ONLN) + 1 ) / 2 ))}
R=$ROOT/upstream/swarm-math/$SWARM_MATH_DIR
P=$ROOT/upstream/ramsey-pooled-prices
log() { printf '%s %s\n' "$(date -u +%FT%TZ)" "$*"; }

upstream() {
  bash scripts/fetch.sh
  cd "$R"
  test "$(cat lean-toolchain)" = "$LEAN_TOOLCHAIN"
  test "$(lake env lean --githash)" = "$LEAN_GITHASH"
  grep -q "\"rev\": \"$MATHLIB_COMMIT\"" lake-manifest.json
  log "Downloading the official mathlib cache"
  lake exe cache get
  local targets
  targets=$( { grep -h '^import Subthree\.' "$P"/revision3/{Fine,Heat,Peak,Pool,Window}/*.lean
               printf 'import %s\n' Subthree.Listed Subthree.Initial Overlaps.Ramsey; } | awk '{print $2}' | sort -u )
  log "Compiling the upstream closure of $(echo $targets | wc -w | tr -d ' ') entry modules with $JOBS jobs"
  POOL_JOBS=$JOBS LEAN_NUM_THREADS=1 lake env python3 -B "$P/compile.py" $targets
  cd "$ROOT"
  log "Upstream modules are built"
}

generate() {
  log "Rebuilding offers.json and the certificate modules"
  python3 -IB certificate/assemble.py upstream
  rm -rf build/src
  python3 -B generate/generate.py upstream certificate build/src
}

certificate() {
  log "Exact rational checks of the certificate (Python standard library)"
  (cd certificate && bash check.sh)
}

AXIOMS='Classical.choice FineSolo.validated._native.native_decide.ax_1_1 Heat.Scalar.checked._native.native_decide.ax_1_1 Heat.Schedule.verified._native.native_decide.ax_1_1 Peak.Proof.allCovered._native.native_decide.ax_1_1 Quot.sound Tuned.Proof.bracketed._native.native_decide.ax_1_1 Tuned.Proof.ordered._native.native_decide.ax_1_1 Tuned.Proof.passed._native.native_decide.ax_1_1 Tuned.Proof.validOffers._native.native_decide.ax_1_1 propext'

lean_stage() {
  local G=$ROOT/build/obj/grenfell T=$ROOT/build/obj/proof base
  test "$(lean --githash)" = "$LEAN_GITHASH"
  base=$(cd "$R" && lake env printenv LEAN_PATH)
  rm -rf build/obj
  export LEAN_NUM_THREADS=${LEAN_NUM_THREADS:-1}
  log "Compiling Grenfell's revision 3 at the pinned commit"
  LEAN_PATH="$G:$R/.lake/build/lib/lean:$base" JOBS=$JOBS \
    python3 -B scripts/compile_tree.py "$P/revision3" "$G" Window.Final Heat.Spans
  log "Compiling this proof"
  export LEAN_PATH="$G:$T:$R/.lake/build/lib/lean:$base"
  JOBS=$JOBS python3 -B scripts/compile_tree.py build/src "$T" FinalBound
  cp generate/RejectTuned.lean build/src/
  (cd build/src && lean RejectTuned.lean) > build/logs/reject.log 2>&1
  log "Ten altered certificate rows are rejected"
  log "Checking the final theorem and its axioms"
  cat > build/src/Audit.lean <<'LEAN'
import FinalBound
set_option pp.fullNames true
#check @Tuned.final_bound
#print axioms Tuned.final_bound
#print axioms Tuned.sharp
#print axioms Tuned.diagonal
#print axioms Tuned.exact_graph
LEAN
  (cd build/src && lean Audit.lean) > build/logs/audit.log 2>&1
  python3 -B - build/logs/audit.log "$AXIOMS" <<'PY'
import re, sys
text = open(sys.argv[1]).read()
found = {m: sorted(re.split(r',\s*', a)) for m, a in re.findall(r"'([^']+)' depends on axioms:\s*\[([^\]]*)\]", text)}
expected = sorted(sys.argv[2].split())
names = ['Tuned.final_bound', 'Tuned.sharp', 'Tuned.diagonal', 'Tuned.exact_graph']
assert 'sorry' not in text and all(found.get(n) == expected for n in names), found
print('Axioms of', ', '.join(names), 'are exactly:'); print('  ' + '\n  '.join(expected))
PY
  log "Replaying the new modules in the kernel with leanchecker"
  local mods
  mods=$(cd build/src && find Tuned -name '*.lean' | sed 's/\.lean$//; s#/#.#g' | sort)
  test "$(echo $mods | wc -w)" -eq 13
  (cd build/src && leanchecker -v FinalBound SharpComplete Sharp Complete Conditional Interface GraphConclusion $mods) \
    > build/logs/leanchecker.log 2>&1
  tail -3 build/logs/leanchecker.log
  log "PASS: Tuned.final_bound is proved from public sources"
}

mkdir -p build/logs
case ${1:-all} in
  upstream) upstream ;;
  generate) generate ;;
  certificate) certificate ;;
  lean) lean_stage ;;
  all) upstream; generate; lean_stage ;;
  *) echo "unknown stage $1" >&2; exit 2 ;;
esac
