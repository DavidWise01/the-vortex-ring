#!/bin/bash
# The gate. Three checks, all must hold, or the build fails:
#  1. AxisSwirl.lean compiles with 0 errors and 0 warnings
#  2. KnownBad.lean (two FALSE claims) is REJECTED with exactly 2 errors   [the known-bad that must make noise]
#  3. every theorem rests on no axiom beyond propext / Quot.sound (no sorryAx, no Classical.choice, nothing invented)
set -u; cd "$(dirname "$0")/../lean"; fail=0
out=$(lean -o AxisSwirl.olean AxisSwirl.lean 2>&1); e=$(grep -c ': error' <<<"$out"); w=$(grep -c ': warning' <<<"$out")
echo "1 compile: errors=$e warnings=$w"; [ "$e" = 0 ] && [ "$w" = 0 ] || fail=1
kb=$(LEAN_PATH=$PWD lean KnownBad.lean 2>&1 | grep -c ': error'); echo "2 known-bad: errors=$kb (must be 2)"; [ "$kb" = 2 ] || fail=1
src_ax=$(grep -cE '^\s*(private\s+|protected\s+)?axiom\b' AxisSwirl.lean); echo "3a axiom lines in source: $src_ax (must be 0)"; [ "$src_ax" = 0 ] || fail=1
cat > /tmp/ax_$$.lean <<'LEAN'
import Lean
import AxisSwirl
open Lean in
#eval show CoreM Unit from do
  let env ← getEnv
  let some idx := env.getModuleIdx? `AxisSwirl | throwError "module not found"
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
ax=$(LEAN_PATH=$PWD lean /tmp/ax_$$.lean 2>&1); grep OUTSIDE <<<"$ax"; set -- $(grep -oE 'AXSUM [0-9]+ [0-9]+' <<<"$ax" | cut -d' ' -f2-)
echo "3b axioms: theorems=${1:-?} outside-the-basics=${2:-?} (every theorem in the module, any name)"; [ "${1:-0}" -gt 0 ] && [ "${2:-1}" = 0 ] || fail=1
rm -f /tmp/ax_$$.lean AxisSwirl.olean AxisSwirl.ilean; [ $fail = 0 ] && echo "GATE: PASS" || { echo "GATE: FAIL"; exit 1; }
