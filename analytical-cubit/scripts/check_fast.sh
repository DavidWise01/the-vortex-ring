#!/bin/bash
# The FAST gate · analytical cubit · v0+8. For every change. The full gate (check.sh) stays the gate of record and runs in CI.
#  F0 coverage: every lean/KnownBad*.lean in the folder is in KB_LIST below, or this gate fails (a dropped known-bad makes noise)
#  F1 Dot.lean compiles, 0 errors, 0 warnings
#  F2 every known-bad rejected with exactly 2 errors, both by `decide`
#  F3 axioms: no axiom lines; every theorem rests on propext / Quot.sound at most
#  F4 the scorers that each finish under 15 s (timed v0+8): v0 0.2 s, v0+5 8.4 s, v0+7 10.8 s
# Usage: check_fast.sh [--coverage-only]
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1   # v0+20
export OPENBLAS_CORETYPE=Haswell   # v0+21 Rec 2: the AVX-512 kernel disagrees with every other kernel by ~1e-9; pin the common one
export NPY_ENABLE_CPU_FEATURES=X86_V3   # v0+24b: numpy's AVX-512 dispatch (X86_V4) differs from AVX2-only runners by ~1e-13; pin the common level
set -u; cd "$(dirname "$0")/../lean"; fail=0
KB_LIST="KnownBad1 KnownBad2 KnownBad3 KnownBad4 KnownBad5 KnownBad6 KnownBad7 KnownBad8 KnownBad9 KnownBad10 KnownBad11 KnownBad12 KnownBad13 KnownBad14 KnownBad15 KnownBad16 KnownBad17 KnownBad18 KnownBad19 KnownBad20 KnownBad21 KnownBad22 KnownBad23 KnownBad24 KnownBad25 KnownBad26 KnownBad27 KnownBad28 KnownBad29 KnownBad30 KnownBad31 KnownBad32 KnownBad33 KnownBad34 KnownBad35 KnownBad36 KnownBad37 KnownBad38 KnownBad39 KnownBad40 KnownBad41 KnownBad42 KnownBad43 KnownBad44 KnownBad45 KnownBad46 KnownBad47 KnownBad48 KnownBad49 KnownBad50 KnownBad51 KnownBad52 KnownBad53 KnownBad54 KnownBad55 KnownBad56 KnownBad57 KnownBad58 KnownBad59 KnownBad60 KnownBad61 KnownBad62 KnownBad63 KnownBad64 KnownBad65 KnownBad66 KnownBad67 KnownBad68 KnownBad69 KnownBad70 KnownBad71 KnownBad72 KnownBad73 KnownBad74 KnownBad75 KnownBad76 KnownBad77 KnownBad78 KnownBad79 KnownBad80 KnownBad81 KnownBad82 KnownBad83 KnownBad84 KnownBad85 KnownBad86 KnownBad87"
miss=0; for f in KnownBad*.lean; do n=${f%.lean}; grep -qw "$n" <<<"$KB_LIST" || { echo "F0 MISSING from fast gate: $n"; miss=$((miss+1)); }; done
echo "F0 coverage: $(ls KnownBad*.lean | wc -l) known-bads on disk, $miss missing from the list (must be 0)"; [ $miss = 0 ] || fail=1
if [ "${1:-}" = "--coverage-only" ]; then [ $fail = 0 ] && echo "FAST COVERAGE: PASS" || { echo "FAST COVERAGE: FAIL"; exit 1; }; exit 0; fi
command -v lean >/dev/null || { echo "NO LEAN ON PATH"; echo "FAST GATE: FAIL"; exit 1; }
# v0+15 · budget: real, but fair. Idle = 1-minute load < 0.5 AND no other simulation or Lean process running.
BUDGET=${FAST_BUDGET:-60}
load1=$(cut -d' ' -f1 /proc/loadavg); others=$(ps -eo pid,args | grep -E "run_calls|five_|/lean |lean -o|burn_cpu" | grep -v grep | grep -vw $$ | wc -l)
idle=$(awk -v l="$load1" -v o="$others" 'BEGIN{print (l < 0.5 && o == 0) ? 1 : 0}')
t0=$(date +%s)
out=$(lean -o Dot.olean Dot.lean 2>&1); e=$(grep -c ': error' <<<"$out"); w=$(grep -c ': warning' <<<"$out")
echo "F1 compile: errors=$e warnings=$w"; [ "$e" = 0 ] && [ "$w" = 0 ] || fail=1
for n in $KB_LIST; do o=$(LEAN_PATH=$PWD lean $n.lean 2>&1); a=$(grep -c ': error' <<<"$o"); b=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$o")
  echo "F2 $n: errors=$a by-decide=$b (must be 2 and 2)"; [ "$a" = 2 ] && [ "$b" = 2 ] || fail=1; done
src_ax=$(grep -cE '^\s*(private\s+|protected\s+)?axiom\b' Dot.lean); echo "F3a axiom lines: $src_ax (must be 0)"; [ "$src_ax" = 0 ] || fail=1
cat > /tmp/axf_$$.lean <<'LEAN'
import Lean
import Dot
open Lean in
#eval show CoreM Unit from do
  let env ← getEnv
  let some idx := env.getModuleIdx? `Dot | throwError "module not found"
  let mut n := 0; let mut bad := 0
  for (c, ci) in env.constants.map₁.toList do
    if env.getModuleIdxFor? c == some idx then
      if let .thmInfo _ := ci then
        n := n + 1
        for a in (← collectAxioms c) do
          if a != ``propext && a != ``Quot.sound then
            bad := bad + 1
            IO.println s!"OUTSIDE {c} uses {a}"
  IO.println s!"AXSUM {n} {bad}"
LEAN
ax=$(LEAN_PATH=$PWD lean /tmp/axf_$$.lean 2>&1); grep OUTSIDE <<<"$ax"; set -- $(grep -oE 'AXSUM [0-9]+ [0-9]+' <<<"$ax" | cut -d' ' -f2-)
echo "F3b axioms: theorems=${1:-?} outside-the-basics=${2:-?}"; [ "${1:-0}" -gt 0 ] && [ "${2:-1}" = 0 ] || fail=1
for s in run_calls.py run_calls_v5.py run_calls_v7.py run_calls_v11.py run_calls_v12.py run_calls_v14.py run_calls_v15.py run_calls_v16.py run_calls_v17.py precision_probe.py run_calls_v18.py run_calls_v19.py run_calls_v20.py run_calls_v21.py run_calls_v21b.py run_calls_v30.py run_calls_v31.py run_calls_v33.py; do r=$(python3 ../tests/$s 2>&1); rc=$?; echo "F4 $s: $(tail -1 <<<"$r")"; [ $rc = 0 ] || fail=1; done
rm -f /tmp/axf_$$.lean Dot.olean Dot.ilean
el=$(( $(date +%s) - t0 ))
if [ "$idle" = 1 ]; then
  if [ $el -le $BUDGET ]; then echo "BUDGET: PASS ($el s ≤ $BUDGET s, idle at start: load $load1)"; else echo "BUDGET: FAIL ($el s > $BUDGET s, idle at start: load $load1)"; fail=1; fi
else echo "BUDGET: not measured ($el s; not idle at start: load $load1, other processes $others)"; fi
[ $fail = 0 ] && echo "FAST GATE: PASS" || { echo "FAST GATE: FAIL"; exit 1; }
