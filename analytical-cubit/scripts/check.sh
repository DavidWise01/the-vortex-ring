#!/bin/bash
# The gate · analytical cubit · v0 2026-12-15. All checks must hold.
#  1  Dot.lean compiles, 0 errors, 0 warnings
#  2  KnownBad1.lean (two FALSE claims) rejected with exactly 2 errors, each by `decide` finding them false
#  3a no axiom lines in source; 3b every theorem rests on propext / Quot.sound at most
#  4  the simulator scores A1-A8, including 3 known-bads that must make noise

export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1   # v0+20 Rec 2: single-threaded maths everywhere
export OPENBLAS_CORETYPE=Haswell   # v0+21 Rec 2: the AVX-512 kernel disagrees with every other kernel by ~1e-9; pin the common one
export NPY_ENABLE_CPU_FEATURES=X86_V3   # v0+24b: numpy's AVX-512 dispatch (X86_V4) differs from AVX2-only runners by ~1e-13; pin the common level
set -u; cd "$(dirname "$0")/../lean"; fail=0
source ../scripts/gate_lib.sh   # v0+47: x / exok, the exit-code wrapper
command -v lean >/dev/null || { echo "0 NO LEAN ON PATH: nothing can be checked"; echo "GATE: FAIL"; exit 1; }
out=$(lean -o Dot.olean Dot.lean 2>&1); e=$(grep -c ': error' <<<"$out"); w=$(grep -c ': warning' <<<"$out")
echo "1 compile: errors=$e warnings=$w"; [ "$e" = 0 ] && [ "$w" = 0 ] || fail=1
kbo=$(LEAN_PATH=$PWD lean KnownBad1.lean 2>&1); kb=$(grep -c ': error' <<<"$kbo"); kd=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo")
echo "2 known-bad (singlet symmetric, T+ blind): errors=$kb by-decide=$kd (must be 2 and 2)"; [ "$kb" = 2 ] && [ "$kd" = 2 ] || fail=1
kbo2=$(LEAN_PATH=$PWD lean KnownBad2.lean 2>&1); kb2=$(grep -c ': error' <<<"$kbo2"); kd2=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo2")
echo "2b known-bad v0+1 (gradient commutes, (0,2) counted as spin up): errors=$kb2 by-decide=$kd2 (must be 2 and 2)"; [ "$kb2" = 2 ] && [ "$kd2" = 2 ] || fail=1   # v0+1
kbo3=$(LEAN_PATH=$PWD lean KnownBad3.lean 2>&1); kb3=$(grep -c ': error' <<<"$kbo3"); kd3=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo3")
echo "2c known-bad v0+2 (switch kills the singleton, same-sign tunnel spares T0): errors=$kb3 by-decide=$kd3 (must be 2 and 2)"; [ "$kb3" = 2 ] && [ "$kd3" = 2 ] || fail=1   # v0+2
kbo4=$(LEAN_PATH=$PWD lean KnownBad4.lean 2>&1); kb4=$(grep -c ': error' <<<"$kbo4"); kd4=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo4")
echo "2d known-bad v0+3 (transverse field keeps g, gradient spares the singleton): errors=$kb4 by-decide=$kd4 (must be 2 and 2)"; [ "$kb4" = 2 ] && [ "$kd4" = 2 ] || fail=1   # v0+3
kbo5=$(LEAN_PATH=$PWD lean KnownBad5.lean 2>&1); kb5=$(grep -c ': error' <<<"$kbo5"); kd5=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo5")
echo "2e known-bad v0+4 (S_z commutes with a transverse field, with spin-flip tunnelling): errors=$kb5 by-decide=$kd5 (must be 2 and 2)"; [ "$kb5" = 2 ] && [ "$kd5" = 2 ] || fail=1   # v0+4
kbo6=$(LEAN_PATH=$PWD lean KnownBad6.lean 2>&1); kb6=$(grep -c ': error' <<<"$kbo6"); kd6=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo6")
echo "2f known-bad v0+5 (spin-flip tunnel keeps the room, the room is empty): errors=$kb6 by-decide=$kd6 (must be 2 and 2)"; [ "$kb6" = 2 ] && [ "$kd6" = 2 ] || fail=1   # v0+5
kbo7=$(LEAN_PATH=$PWD lean KnownBad7.lean 2>&1); kb7=$(grep -c ': error' <<<"$kbo7"); kd7=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo7")
echo "2g known-bad v0+6 (spin-flip step keeps the room, gradient step does nothing): errors=$kb7 by-decide=$kd7 (must be 2 and 2)"; [ "$kb7" = 2 ] && [ "$kd7" = 2 ] || fail=1   # v0+6
kbo8=$(LEAN_PATH=$PWD lean KnownBad8.lean 2>&1); kb8=$(grep -c ': error' <<<"$kbo8"); kd8=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo8")
echo "2h known-bad v0+7 (echo cancels a collinear error, echo cancels drift): errors=$kb8 by-decide=$kd8 (must be 2 and 2)"; [ "$kb8" = 2 ] && [ "$kd8" = 2 ] || fail=1   # v0+7
kbo9=$(LEAN_PATH=$PWD lean KnownBad9.lean 2>&1); kb9=$(grep -c ': error' <<<"$kbo9"); kd9=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo9")
echo "2i known-bad v0+8 (BB1 cancels at 90 and at 120 degrees): errors=$kb9 by-decide=$kd9 (must be 2 and 2)"; [ "$kb9" = 2 ] && [ "$kd9" = 2 ] || fail=1   # v0+8
kbo10=$(LEAN_PATH=$PWD lean KnownBad10.lean 2>&1); kb10=$(grep -c ': error' <<<"$kbo10"); kd10=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo10")
echo "2j known-bad v0+9 (half relation cancels, wrong-sign 2π turn cancels y): errors=$kb10 by-decide=$kd10 (must be 2 and 2)"; [ "$kb10" = 2 ] && [ "$kd10" = 2 ] || fail=1   # v0+9
kbo11=$(LEAN_PATH=$PWD lean KnownBad11.lean 2>&1); kb11=$(grep -c ': error' <<<"$kbo11"); kd11=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo11")
echo "2k known-bad v0+10 (reflection lands on +s, reflecting n_2φ also gives n_−φ): errors=$kb11 by-decide=$kd11 (must be 2 and 2)"; [ "$kb11" = 2 ] && [ "$kd11" = 2 ] || fail=1   # v0+10
kbo12=$(LEAN_PATH=$PWD lean KnownBad12.lean 2>&1); kb12=$(grep -c ': error' <<<"$kbo12"); kd12=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo12")
echo "2l known-bad v0+11 (second order adds, first order ignores step order): errors=$kb12 by-decide=$kd12 (must be 2 and 2)"; [ "$kb12" = 2 ] && [ "$kd12" = 2 ] || fail=1   # v0+11
kbo13=$(LEAN_PATH=$PWD lean KnownBad13.lean 2>&1); kb13=$(grep -c ': error' <<<"$kbo13"); kd13=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo13")
echo "2m known-bad v0+12 (mixed terms vanish, cross term symmetric): errors=$kb13 by-decide=$kd13 (must be 2 and 2)"; [ "$kb13" = 2 ] && [ "$kd13" = 2 ] || fail=1   # v0+12
kbo14=$(LEAN_PATH=$PWD lean KnownBad14.lean 2>&1); kb14=$(grep -c ': error' <<<"$kbo14"); kd14=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo14")
echo "2n known-bad v0+13 (one slot is enough, self-cross nonzero): errors=$kb14 by-decide=$kd14 (must be 2 and 2)"; [ "$kb14" = 2 ] && [ "$kd14" = 2 ] || fail=1   # v0+13
kbo15=$(LEAN_PATH=$PWD lean KnownBad15.lean 2>&1); kb15=$(grep -c ': error' <<<"$kbo15"); kd15=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo15")
echo "2o known-bad v0+14 (k = 1, outer turns count): errors=$kb15 by-decide=$kd15 (must be 2 and 2)"; [ "$kb15" = 2 ] && [ "$kd15" = 2 ] || fail=1   # v0+14
kbo16=$(LEAN_PATH=$PWD lean KnownBad16.lean 2>&1); kb16=$(grep -c ': error' <<<"$kbo16"); kd16=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo16")
echo "2p known-bad v0+15 (widening unties, swap unties): errors=$kb16 by-decide=$kd16 (must be 2 and 2)"; [ "$kb16" = 2 ] && [ "$kd16" = 2 ] || fail=1   # v0+15
kbo17=$(LEAN_PATH=$PWD lean KnownBad17.lean 2>&1); kb17=$(grep -c ': error' <<<"$kbo17"); kd17=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo17")
echo "2q known-bad v0+16 (cosine longer, steepness-free): errors=$kb17 by-decide=$kd17 (must be 2 and 2)"; [ "$kb17" = 2 ] && [ "$kd17" = 2 ] || fail=1   # v0+16
kbo18=$(LEAN_PATH=$PWD lean KnownBad18.lean 2>&1); kb18=$(grep -c ': error' <<<"$kbo18"); kd18=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo18")
echo "2r known-bad v0+17 (more time at the landing costs nothing elsewhere): errors=$kb18 by-decide=$kd18 (must be 2 and 2)"; [ "$kb18" = 2 ] && [ "$kd18" = 2 ] || fail=1   # v0+17
kbo19=$(LEAN_PATH=$PWD lean KnownBad19.lean 2>&1); kb19=$(grep -c ': error' <<<"$kbo19"); kd19=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo19")
echo "2s known-bad v0+18 (rounding always makes machines agree): errors=$kb19 by-decide=$kd19 (must be 2 and 2)"; [ "$kb19" = 2 ] && [ "$kd19" = 2 ] || fail=1   # v0+18
kbo20=$(LEAN_PATH=$PWD lean KnownBad20.lean 2>&1); kb20=$(grep -c ': error' <<<"$kbo20"); kd20=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo20")
echo "2t known-bad v0+19 (a residual is as exact as its own size): errors=$kb20 by-decide=$kd20 (must be 2 and 2)"; [ "$kb20" = 2 ] && [ "$kd20" = 2 ] || fail=1   # v0+19
kbo21=$(LEAN_PATH=$PWD lean KnownBad21.lean 2>&1); kb21=$(grep -c ': error' <<<"$kbo21"); kd21=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo21")
echo "2u known-bad v0+20 (rounded addition is associative): errors=$kb21 by-decide=$kd21 (must be 2 and 2)"; [ "$kb21" = 2 ] && [ "$kd21" = 2 ] || fail=1   # v0+20
kbo22=$(LEAN_PATH=$PWD lean KnownBad22.lean 2>&1); kb22=$(grep -c ': error' <<<"$kbo22"); kd22=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo22")
echo "2v known-bad v0+21 (a finer step never changes the answer): errors=$kb22 by-decide=$kd22 (must be 2 and 2)"; [ "$kb22" = 2 ] && [ "$kd22" = 2 ] || fail=1   # v0+21
kbo23=$(LEAN_PATH=$PWD lean KnownBad23.lean 2>&1); kb23=$(grep -c ': error' <<<"$kbo23"); kd23=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo23")
echo "2w known-bad v0+22 (convergence means the next halving moves nothing): errors=$kb23 by-decide=$kd23 (must be 2 and 2)"; [ "$kb23" = 2 ] && [ "$kd23" = 2 ] || fail=1   # v0+22
kbo24=$(LEAN_PATH=$PWD lean KnownBad24.lean 2>&1); kb24=$(grep -c ': error' <<<"$kbo24"); kd24=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo24")
echo "2x known-bad v0+23 (a verdict survives any input change): errors=$kb24 by-decide=$kd24 (must be 2 and 2)"; [ "$kb24" = 2 ] && [ "$kd24" = 2 ] || fail=1   # v0+23
kbo25=$(LEAN_PATH=$PWD lean KnownBad25.lean 2>&1); kb25=$(grep -c ': error' <<<"$kbo25"); kd25=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo25")
echo "2y known-bad v0+24 (two identical copies prove it can be made again): errors=$kb25 by-decide=$kd25 (must be 2 and 2)"; [ "$kb25" = 2 ] && [ "$kd25" = 2 ] || fail=1   # v0+24
kbo26=$(LEAN_PATH=$PWD lean KnownBad26.lean 2>&1); kb26=$(grep -c ': error' <<<"$kbo26"); kd26=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo26")
echo "2z known-bad v0+25 (machines agree on all features): errors=$kb26 by-decide=$kd26 (must be 2 and 2)"; [ "$kb26" = 2 ] && [ "$kd26" = 2 ] || fail=1   # v0+25
kbo27=$(LEAN_PATH=$PWD lean KnownBad27.lean 2>&1); kb27=$(grep -c ': error' <<<"$kbo27"); kd27=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo27")
echo "2aa known-bad v0+26 (moves under m/2 each suffice): errors=$kb27 by-decide=$kd27 (must be 2 and 2)"; [ "$kb27" = 2 ] && [ "$kd27" = 2 ] || fail=1   # v0+26
kbo28=$(LEAN_PATH=$PWD lean KnownBad28.lean 2>&1); kb28=$(grep -c ': error' <<<"$kbo28"); kd28=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo28")
echo "2ab known-bad v0+27 (a ratio under ½ means order ≥ 1): errors=$kb28 by-decide=$kd28 (must be 2 and 2)"; [ "$kb28" = 2 ] && [ "$kd28" = 2 ] || fail=1   # v0+27
kbo29=$(LEAN_PATH=$PWD lean KnownBad29.lean 2>&1); kb29=$(grep -c ': error' <<<"$kbo29"); kd29=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo29")
echo "2ac known-bad v0+28 (the pick stands if one match stands): errors=$kb29 by-decide=$kd29 (must be 2 and 2)"; [ "$kb29" = 2 ] && [ "$kd29" = 2 ] || fail=1   # v0+28
kbo30=$(LEAN_PATH=$PWD lean KnownBad30.lean 2>&1); kb30=$(grep -c ': error' <<<"$kbo30"); kd30=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo30")
echo "2ad known-bad v0+29 (a path that reverses doesn't converge): errors=$kb30 by-decide=$kd30 (must be 2 and 2)"; [ "$kb30" = 2 ] && [ "$kd30" = 2 ] || fail=1   # v0+29
kbo31=$(LEAN_PATH=$PWD lean KnownBad31.lean 2>&1); kb31=$(grep -c ': error' <<<"$kbo31"); kd31=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo31")
echo "2ae known-bad v0+30 (a quantity that converges still converges after rounding): errors=$kb31 by-decide=$kd31 (must be 2 and 2)"; [ "$kb31" = 2 ] && [ "$kd31" = 2 ] || fail=1   # v0+30
kbo32=$(LEAN_PATH=$PWD lean KnownBad32.lean 2>&1); kb32=$(grep -c ': error' <<<"$kbo32"); kd32=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo32")
echo "2af known-bad v0+31 (the vertex moves no more than the data does): errors=$kb32 by-decide=$kd32 (must be 2 and 2)"; [ "$kb32" = 2 ] && [ "$kd32" = 2 ] || fail=1   # v0+31
kbo33=$(LEAN_PATH=$PWD lean KnownBad33.lean 2>&1); kb33=$(grep -c ': error' <<<"$kbo33"); kd33=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo33")
echo "2ag known-bad v0+32 (one-way round-off stays within √N·ε): errors=$kb33 by-decide=$kd33 (must be 2 and 2)"; [ "$kb33" = 2 ] && [ "$kd33" = 2 ] || fail=1   # v0+32
kbo34=$(LEAN_PATH=$PWD lean KnownBad34.lean 2>&1); kb34=$(grep -c ': error' <<<"$kbo34"); kd34=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo34")
echo "2ah known-bad v0+33 (finer steps always help): errors=$kb34 by-decide=$kd34 (must be 2 and 2)"; [ "$kb34" = 2 ] && [ "$kd34" = 2 ] || fail=1   # v0+33
kbo35=$(LEAN_PATH=$PWD lean KnownBad35.lean 2>&1); kb35=$(grep -c ': error' <<<"$kbo35"); kd35=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo35")
echo "2ai known-bad v0+34 (each error alone under the slack suffices): errors=$kb35 by-decide=$kd35 (must be 2 and 2)"; [ "$kb35" = 2 ] && [ "$kd35" = 2 ] || fail=1   # v0+34
kbo36=$(LEAN_PATH=$PWD lean KnownBad36.lean 2>&1); kb36=$(grep -c ': error' <<<"$kbo36"); kd36=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo36")
echo "2aj known-bad v0+35 (a k covering the average covers every case): errors=$kb36 by-decide=$kd36 (must be 2 and 2)"; [ "$kb36" = 2 ] && [ "$kd36" = 2 ] || fail=1   # v0+35
kbo37=$(LEAN_PATH=$PWD lean KnownBad37.lean 2>&1); kb37=$(grep -c ': error' <<<"$kbo37"); kd37=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo37")
echo "2ak known-bad v0+36 (1% of the bar is always safe): errors=$kb37 by-decide=$kd37 (must be 2 and 2)"; [ "$kb37" = 2 ] && [ "$kd37" = 2 ] || fail=1   # v0+36
kbo38=$(LEAN_PATH=$PWD lean KnownBad38.lean 2>&1); kb38=$(grep -c ': error' <<<"$kbo38"); kd38=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo38")
echo "2al known-bad v0+37 (held under one variant, so under every variant): errors=$kb38 by-decide=$kd38 (must be 2 and 2)"; [ "$kb38" = 2 ] && [ "$kd38" = 2 ] || fail=1   # v0+37
kbo39=$(LEAN_PATH=$PWD lean KnownBad39.lean 2>&1); kb39=$(grep -c ': error' <<<"$kbo39"); kd39=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo39")
echo "2am known-bad v0+38 (a bound on steps alone covers one long leap): errors=$kb39 by-decide=$kd39 (must be 2 and 2)"; [ "$kb39" = 2 ] && [ "$kd39" = 2 ] || fail=1   # v0+38
kbo40=$(LEAN_PATH=$PWD lean KnownBad40.lean 2>&1); kb40=$(grep -c ': error' <<<"$kbo40"); kd40=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo40")
echo "2an known-bad v0+39 (a small error in P means a small error in every answer): errors=$kb40 by-decide=$kd40 (must be 2 and 2)"; [ "$kb40" = 2 ] && [ "$kd40" = 2 ] || fail=1   # v0+39
kbo41=$(LEAN_PATH=$PWD lean KnownBad41.lean 2>&1); kb41=$(grep -c ': error' <<<"$kbo41"); kd41=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo41")
echo "2ao known-bad v0+40 (a reading that held under a small nudge holds under a bigger one): errors=$kb41 by-decide=$kd41 (must be 2 and 2)"; [ "$kb41" = 2 ] && [ "$kd41" = 2 ] || fail=1   # v0+40
kbo42=$(LEAN_PATH=$PWD lean KnownBad42.lean 2>&1); kb42=$(grep -c ': error' <<<"$kbo42"); kd42=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo42")
echo "2ap known-bad v0+41 (random signs bound biased rounding): errors=$kb42 by-decide=$kd42 (must be 2 and 2)"; [ "$kb42" = 2 ] && [ "$kd42" = 2 ] || fail=1   # v0+41
kbo43=$(LEAN_PATH=$PWD lean KnownBad43.lean 2>&1); kb43=$(grep -c ': error' <<<"$kbo43"); kd43=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo43")
echo "2aq known-bad v0+42 (an eigenvector's error is at most the matrix's error): errors=$kb43 by-decide=$kd43 (must be 2 and 2)"; [ "$kb43" = 2 ] && [ "$kd43" = 2 ] || fail=1   # v0+42
kbo44=$(LEAN_PATH=$PWD lean KnownBad44.lean 2>&1); kb44=$(grep -c ': error' <<<"$kbo44"); kd44=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo44")
echo "2ar known-bad v0+43 (a small gap makes the propagator's error large): errors=$kb44 by-decide=$kd44 (must be 2 and 2)"; [ "$kb44" = 2 ] && [ "$kd44" = 2 ] || fail=1   # v0+43
kbo45=$(LEAN_PATH=$PWD lean KnownBad45.lean 2>&1); kb45=$(grep -c ': error' <<<"$kbo45"); kd45=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo45")
echo "2as known-bad v0+44 (a charge cut to 32 bits never undercharges): errors=$kb45 by-decide=$kd45 (must be 2 and 2)"; [ "$kb45" = 2 ] && [ "$kd45" = 2 ] || fail=1   # v0+44
kbo46=$(LEAN_PATH=$PWD lean KnownBad46.lean 2>&1); kb46=$(grep -c ': error' <<<"$kbo46"); kd46=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo46")
echo "2at known-bad v0+45 (a flipped comparison can leave every answer unchanged): errors=$kb46 by-decide=$kd46 (must be 2 and 2)"; [ "$kb46" = 2 ] && [ "$kd46" = 2 ] || fail=1   # v0+45
kbo47=$(LEAN_PATH=$PWD lean KnownBad47.lean 2>&1); kb47=$(grep -c ': error' <<<"$kbo47"); kd47=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo47")
echo "2au known-bad v0+46 (if the chosen set changes, the count changes): errors=$kb47 by-decide=$kd47 (must be 2 and 2)"; [ "$kb47" = 2 ] && [ "$kd47" = 2 ] || fail=1   # v0+46
kbo48=$(LEAN_PATH=$PWD lean KnownBad48.lean 2>&1); kb48=$(grep -c ': error' <<<"$kbo48"); kd48=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo48")
echo "2av known-bad v0+47 (some list with more than half chosen keeps its count when swapped): errors=$kb48 by-decide=$kd48 (must be 2 and 2)"; [ "$kb48" = 2 ] && [ "$kd48" = 2 ] || fail=1   # v0+47
kbo49=$(LEAN_PATH=$PWD lean KnownBad49.lean 2>&1); kb49=$(grep -c ': error' <<<"$kbo49"); kd49=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo49")
echo "2aw known-bad v0+48 (the exit flip is never a no-op, in Python's exit rule): errors=$kb49 by-decide=$kd49 (must be 2 and 2)"; [ "$kb49" = 2 ] && [ "$kd49" = 2 ] || fail=1   # v0+48
kbo50=$(LEAN_PATH=$PWD lean KnownBad50.lean 2>&1); kb50=$(grep -c ': error' <<<"$kbo50"); kd50=$(grep -c 'Tactic `decide` proved that the proposition' <<<"$kbo50")
echo "2ax known-bad v0+49 (an and chain flipped to or still evaluates every check): errors=$kb50 by-decide=$kd50 (must be 2 and 2)"; [ "$kb50" = 2 ] && [ "$kd50" = 2 ] || fail=1   # v0+49
src_ax=$(grep -cE '^\s*(private\s+|protected\s+)?axiom\b' Dot.lean); echo "3a axiom lines in source: $src_ax (must be 0)"; [ "$src_ax" = 0 ] || fail=1
cat > /tmp/ax_$$.lean <<'LEAN'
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
ax=$(LEAN_PATH=$PWD lean /tmp/ax_$$.lean 2>&1); grep OUTSIDE <<<"$ax"; set -- $(grep -oE 'AXSUM [0-9]+ [0-9]+' <<<"$ax" | cut -d' ' -f2-)
echo "3b axioms: theorems=${1:-?} outside-the-basics=${2:-?}"; [ "${1:-0}" -gt 0 ] && [ "${2:-1}" = 0 ] || fail=1
echo "4 simulator calls:"; sim=$(python3 ../tests/run_calls.py); rc=$?; sed 's/^/   /' <<<"$sim"; [ $rc = 0 ] || fail=1
echo "4b simulator calls v0+1 (five levels, the pulse):"; sim1=$(python3 ../tests/run_calls_v1.py); rc1=$?; sed 's/^/   /' <<<"$sim1"; [ $rc1 = 0 ] || fail=1   # v0+1
echo "4c simulator calls v0+2 (offset derived, tilt noise):"; sim2=$(python3 ../tests/run_calls_v2.py); rc2=$?; sed 's/^/   /' <<<"$sim2"; [ $rc2 = 0 ] || fail=1   # v0+2
echo "4d simulator calls v0+3 (ramp shape, the last 0.017):"; sim3=$(python3 ../tests/run_calls_v3.py); rc3=$?; sed 's/^/   /' <<<"$sim3"; [ $rc3 = 0 ] || fail=1   # v0+3
echo "4e simulator calls v0+3 (zero-speed landing in a whole pulse, five-level):"; sim3c=$(python3 ../tests/run_calls_v3c.py); rc3c=$?; sed 's/^/   /' <<<"$sim3c"; [ $rc3c = 0 ] || fail=1   # v0+3
echo "4f simulator calls v0+4 (noise during the pulse, rise time):"; sim4=$(python3 ../tests/run_calls_v4.py); rc4=$?; sed 's/^/   /' <<<"$sim4"; [ $rc4 = 0 ] || fail=1   # v0+4
echo "4g five-level 1/f spot check v0+4:"; sim4b=$(python3 ../tests/run_calls_v4b.py 24); rc4b=$?; sed 's/^/   /' <<<"$sim4b"; [ $rc4b = 0 ] || fail=1   # v0+4
echo "4h simulator calls v0+5 (spin-orbit, longer landing):"; sim5=$(python3 ../tests/run_calls_v5.py); rc5=$?; sed 's/^/   /' <<<"$sim5"; [ $rc5 = 0 ] || fail=1   # v0+5
echo "4i simulator calls v0+6 (default recheck, hyperfine):"; sim6=$(python3 ../tests/run_calls_v6.py); rc6=$?; sed 's/^/   /' <<<"$sim6"; [ $rc6 = 0 ] || fail=1   # v0+6
echo "4j hyperfine swap loss, 60 draws (the 200-draw scoring is on record):"; sim6b=$(python3 ../tests/run_calls_v6b.py 60); rc6b=$?; sed 's/^/   /' <<<"$sim6b"; [ $rc6b = 0 ] || fail=1   # v0+6
echo "4k simulator calls v0+7 (composite pulse, hold scan):"; sim7=$(python3 ../tests/run_calls_v7.py); rc7=$?; sed 's/^/   /' <<<"$sim7"; [ $rc7 = 0 ] || fail=1   # v0+7
echo "4l simulator calls v0+8 (BB1 in the five-level model, recorded holds):"; sim8=$(python3 ../tests/run_calls_v8.py); rc8=$?; sed 's/^/   /' <<<"$sim8"; [ $rc8 = 0 ] || fail=1   # v0+8
echo "4n simulator calls v0+9 (averaged tune, fold; recorded holds and fold):"; sim9=$(python3 ../tests/run_calls_v9.py); rc9=$?; sed 's/^/   /' <<<"$sim9"; [ $rc9 = 0 ] || fail=1   # v0+9
echo "4o simulator calls v0+10 (fold + tune, the sideways push in 2x2):"; sim10=$(python3 ../tests/run_calls_v10.py); rc10=$?; sed 's/^/   /' <<<"$sim10"; [ $rc10 = 0 ] || fail=1   # v0+10
echo "4p simulator calls v0+11 (projection, the hum at its source; scans on record):"; sim11=$(python3 ../tests/run_calls_v11.py); rc11=$?; sed 's/^/   /' <<<"$sim11"; [ $rc11 = 0 ] || fail=1   # v0+11
echo "4q simulator calls v0+12 (localize the gap, robust estimator, park further; scans on record):"; sim12=$(python3 ../tests/run_calls_v12.py); rc12=$?; sed 's/^/   /' <<<"$sim12"; [ $rc12 = 0 ] || fail=1   # v0+12
echo "4r simulator calls v0+13 (the mixed term directly, the ripple's source):"; sim13=$(python3 ../tests/run_calls_v13.py); rc13=$?; sed 's/^/   /' <<<"$sim13"; [ $rc13 = 0 ] || fail=1   # v0+13
echo "4s simulator calls v0+14 (ramp length vs the ripple, the floor rule; five-level check on record):"; sim14=$(python3 ../tests/run_calls_v14.py); rc14=$?; sed 's/^/   /' <<<"$sim14"; [ $rc14 = 0 ] || fail=1   # v0+14
echo "4t simulator calls v0+15 (ramp shape; five-level gentle check on record):"; sim15=$(python3 ../tests/run_calls_v15.py); rc15=$?; sed 's/^/   /' <<<"$sim15"; [ $rc15 = 0 ] || fail=1   # v0+15
echo "4u simulator calls v0+16 (landing power; five-level p 3 on record):"; sim16=$(python3 ../tests/run_calls_v16.py); rc16=$?; sed 's/^/   /' <<<"$sim16"; [ $rc16 = 0 ] || fail=1   # v0+16
echo "4v simulator calls v0+17 (sweep-rate schedules vs landing powers):"; sim17=$(python3 ../tests/run_calls_v17.py); rc17=$?; sed 's/^/   /' <<<"$sim17"; [ $rc17 = 0 ] || fail=1   # v0+17
echo "4w precision probe v0+17b (the fit's precision, measured by perturbation):"; pr=$(python3 ../tests/precision_probe.py); rcp=$?; sed 's/^/   /' <<<"$pr"; [ $rcp = 0 ] || fail=1   # v0+17b
echo "4x simulator calls v0+18 (the ripple as an envelope over the fold's class):"; sim18=$(python3 ../tests/run_calls_v18.py); rc18=$?; sed 's/^/   /' <<<"$sim18"; [ $rc18 = 0 ] || fail=1   # v0+18
echo "4y simulator calls v0+19 (why 2π/Δ; A1 on envelopes):"; sim19=$(python3 ../tests/run_calls_v19.py); rc19=$?; sed 's/^/   /' <<<"$sim19"; [ $rc19 = 0 ] || fail=1   # v0+19
echo "4z simulator calls v0+20 (line heights from the ramp; the step-size artifact):"; sim20=$(python3 ../tests/run_calls_v20.py); rc20=$?; sed 's/^/   /' <<<"$sim20"; [ $rc20 = 0 ] || fail=1   # v0+20
echo "4aa simulator calls v0+21 (operating point at a converged step; step-halving accuracy check):"; sim21=$(python3 ../tests/run_calls_v21.py); rc21=$?; sed 's/^/   /' <<<"$sim21"; [ $rc21 = 0 ] || fail=1   # v0+21
echo "4ab kernel probe v0+21 (the 0.93x leaf across forced kernels):"; sim21b=$(python3 ../tests/run_calls_v21b.py); rc21b=$?; sed 's/^/   /' <<<"$sim21b"; [ $rc21b = 0 ] || fail=1   # v0+21
echo "4aj stated amplitude windows v0+30:"; sim30=$(python3 ../tests/run_calls_v30.py); rc30=$?; sed 's/^/   /' <<<"$sim30"; [ $rc30 = 0 ] || fail=1   # v0+30
echo "4ak peak positions by parabola v0+31:"; sim31=$(python3 ../tests/run_calls_v31.py); rc31=$?; sed 's/^/   /' <<<"$sim31"; [ $rc31 = 0 ] || fail=1   # v0+31
echo "4al superseded verdicts (v0+32):"; LIVE_RE='\(([0-9]+) retired:.*verdict lines ([0-9]+).*live ([0-9]+)\)'; sp=$(x python3 ../scripts/superseded.py --self-test; x python3 ../scripts/superseded.py); sed 's/^/   /' <<<"$sp"; exok && grep -q "PASS (both caught)" <<<"$sp" && grep -q "SUPERSEDED: PASS" <<<"$sp" && head -1 <<<"$sp" | grep -q "SUPERSEDED SELF-TEST" && grep -qF "(11 retired: 10 method, 1 round-off" <<<"$sp" && grep -qF "· 9 of 9 checks" <<<"$sp" && [[ "$sp" =~ $LIVE_RE ]] && [ $((BASH_REMATCH[2] - BASH_REMATCH[1])) = "${BASH_REMATCH[3]}" ] || fail=1   # v0+32   # v0+47 x/exok   # v0+47 full-mutation pins: order, the split   # v0+48 kinds pins: the check count, live = verdict lines − retired
echo "4am S1 in long double v0+33:"; sim33=$(python3 ../tests/run_calls_v33.py); rc33=$?; sed 's/^/   /' <<<"$sim33"; [ $rc33 = 0 ] || fail=1   # v0+33
echo "4an drift-bound screen (v0+34):"; c4an_0=$(x python3 ../scripts/drift_screen.py --self-test); c4an_1=$(x python3 ../scripts/drift_screen.py --check); ds=$(jn "$c4an_0" "$c4an_1"); sed 's/^/   /' <<<"$ds"; exok && stpin "$c4an_0" "$c4an_1" && grep -q "PASS (all caught)" <<<"$ds" && grep -q "DRIFT SCREEN: PASS" <<<"$ds" && grep -qF "· 31 of 31 checks" <<<"$c4an_0" && grep -qxF "DRIFT SCREEN direct class (v0+37, long double, the bound law does not apply): 109 verdicts · flipped: none · open at 1x (stake ≥ 0.1): precision_probe:Z2 · measured at 32x: 80 · unscreened at 32x: 29 · drift above k's bound: 33 · still above once κ is in: 0" <<<"$c4an_1" && grep -qxF "DRIFT SCREEN k: covers each of 12 measured drifts one by one (largest drift/bound 0.143, run_calls_v5:S1); G1 slack ≥ 1% of bar on every cleared verdict: yes; reopened: run_calls_v21b:S3" <<<"$c4an_1" && grep -qxF "DRIFT SCREEN: PASS (k = 10; 201 live numeric verdicts; exact by construction: run_calls:A5, run_calls_v4:F5, run_calls_v5:T1; at risk at 1x: 16 (16 zero checks, 15 cleared by measurement, open: run_calls_v21b:S3); at risk at 32x: 16)" <<<"$c4an_1" || fail=1   # v0+34   # v0+47 x/exok   # v0+48 split + stpin   # v0+49 pins: the check count and the three DRIFT SCREEN lines
echo "4ao precision ladder off the stepper (v0+35):"; c4ao_0=$(x python3 ../tests/ladder_v0p35.py --self-test); c4ao_1=$(x python3 ../tests/ladder_v0p35.py); c4ao_2=$(x python3 ../scripts/kernel_spreads.py --self-test); c4ao_3=$(x python3 ../scripts/kernel_spreads.py); ld=$(jn "$c4ao_0" "$c4ao_1" "$c4ao_2" "$c4ao_3"); sed 's/^/   /' <<<"$ld"; exok && stpin "$c4ao_0" "$c4ao_1" && stpin "$c4ao_2" "$c4ao_3" && grep -q "LADDER v0: PASS" <<<"$ld" && grep -q "KERNEL SPREADS SELF-TEST.*PASS" <<<"$ld" && grep -q "LADDER SELF-TEST.*PASS" <<<"$ld" || fail=1   # v0+35   # v0+47 x/exok   # v0+48 split + stpin
echo "4ap numpy SIMD dispatch as a second way for v0+21b S2/S3 (v0+36):"; c4ap_0=$(x python3 ../scripts/kernel_variants.py --self-test); c4ap_1=$(x python3 ../scripts/kernel_variants.py); kv=$(jn "$c4ap_0" "$c4ap_1"); sed 's/^/   /' <<<"$kv"; exok && stpin "$c4ap_0" "$c4ap_1" && grep -q "KERNEL VARIANTS SELF-TEST.*PASS" <<<"$kv" && grep -q "KERNEL VARIANT V1 .*identical=True" <<<"$kv" || fail=1   # v0+36   # v0+47 x/exok   # v0+48 split + stpin
echo "4aq variant-verdict rule and the long-double sweep (v0+37):"; vm0=$(stat -c %y ../records/variant-verdict-v0p37.json); c4aq_0=$(x python3 ../scripts/variant_verdict.py --self-test); c4aq_1=$(x python3 ../scripts/variant_verdict.py); c4aq_2=$(x python3 ../scripts/ldx_sweep.py --self-test); c4aq_3=$(x python3 ../scripts/ldx_sweep.py); vv=$(jn "$c4aq_0" "$c4aq_1" "$c4aq_2" "$c4aq_3"); sed 's/^/   /' <<<"$vv"; exok && stpin "$c4aq_0" "$c4aq_1" && stpin "$c4aq_2" "$c4aq_3" && grep -q "VARIANT VERDICT SELF-TEST.*PASS" <<<"$vv" && grep -q "LDX SWEEP SELF-TEST.*PASS" <<<"$vv" && grep -q "LDX SWEEP 1x: .* flipped 0 " <<<"$vv" && grep -q "VARIANT VERDICT S1: .*→ cleared$" <<<"$vv" && grep -q "VARIANT VERDICT S2: .*→ cleared$" <<<"$vv" && grep -q "VARIANT VERDICT S3: .*→ NOT cleared$" <<<"$vv" && head -1 <<<"$vv" | grep -q "VARIANT VERDICT SELF-TEST" && grep -qE "VARIANT VERDICT S3: recorded False · .* V1 kept .*\(grew\) · V2 kept .*\(SHRANK\) → NOT cleared$" <<<"$vv" && [ "$(stat -c %y ../records/variant-verdict-v0p37.json)" = "$vm0" ] && grep -qF "· 15 of 15 checks" <<<"$vv" || fail=1   # v0+37 · v0+44: the three outcomes are now required (a flipped S1 passed this line in the mutation run)   # v0+47 x/exok   # v0+47 full-mutation pins: order, S3 words, no write   # v0+48 split + stpin   # v0+48 kinds pin: the check count
echo "4ar leap norms and the 32x long-double sweep (v0+38):"; c4ar_0=$(x python3 ../scripts/norms.py --self-test); c4ar_1=$(x python3 ../scripts/norms.py); c4ar_2=$(LDX_OUT=ldx-sweep-v0p38.json x python3 ../scripts/ldx_sweep.py); nr=$(jn "$c4ar_0" "$c4ar_1" "$c4ar_2"); sed 's/^/   /' <<<"$nr"; exok && stpin "$c4ar_0" "$c4ar_1" && grep -q "NORMS SELF-TEST.*PASS" <<<"$nr" && grep -q "LDX SWEEP 32x: .* flipped 0 " <<<"$nr" && grep -qF "NORMS: 29 scorers · largest run_calls_v20 4.047e+07 · dot5 largest run_calls_v9 2.629e+06 · smallest nonzero run_calls_v11 6.292e+00" <<<"$nr" || fail=1   # v0+38   # v0+46 pin   # v0+47 x/exok   # v0+48 split + stpin
echo "4as operand sensitivity κ and simulated round-off (v0+39):"; c4as_0=$(x python3 ../scripts/kappa_sweep.py --self-test); c4as_1=$(x python3 ../scripts/kappa_sweep.py); c4as_2=$(LDX_OUT=ldx-sweep-v0p39.json x python3 ../scripts/ldx_sweep.py); kp=$(jn "$c4as_0" "$c4as_1" "$c4as_2"); sed 's/^/   /' <<<"$kp"; exok && stpin "$c4as_0" "$c4as_1" && grep -q "KAPPA SELF-TEST.*PASS" <<<"$kp" && grep -q "κ-bound covers 33 " <<<"$kp" && grep -q "LDX SWEEP 32x: .* flipped 0 " <<<"$kp" && grep -qF "sim/LD ratio range 0.087 to 6.4e+02" <<<"$kp" || fail=1   # v0+39   # v0+46 pin   # v0+47 x/exok   # v0+48 split + stpin
echo "4at jump distances and the calibrated simulator (v0+40):"; c4at_0=$(x python3 ../scripts/jump_sim.py --self-test); c4at_1=$(x python3 ../scripts/jump_sim.py); js=$(jn "$c4at_0" "$c4at_1"); sed 's/^/   /' <<<"$js"; exok && stpin "$c4at_0" "$c4at_1" && grep -q "JUMP/SIM SELF-TEST.*PASS" <<<"$js" && grep -q "flipped at c = 1: none" <<<"$js" && grep -q "covers 33 of 33" <<<"$js" && grep -q "reached 6 of 12 \[v5:S1,v7:P1,v9:instrument,v3:R2,v3:R4,v4:F4\]" <<<"$js" || fail=1   # v0+40   # v0+45: the reached cases are pinned, not only their count (a 6/6 swap kept the count)   # v0+47 x/exok   # v0+48 split + stpin
echo "4au simulator sign modes and the ladder fill (v0+41):"; c4au_0=$(x python3 ../scripts/sign_modes.py --self-test); c4au_1=$(x python3 ../scripts/sign_modes.py); sm=$(jn "$c4au_0" "$c4au_1"); sed 's/^/   /' <<<"$sm"; exok && stpin "$c4au_0" "$c4au_1" && grep -q "SIGN MODES SELF-TEST.*PASS" <<<"$sm" && grep -q "flips in (300, 500\]" <<<"$sm" || fail=1   # v0+41   # v0+47 x/exok   # v0+48 split + stpin
echo "4av which simulator mode clears which verdict; eigen-gap; referee (v0+42):"; c4av_0=$(x python3 ../scripts/mode_policy.py --self-test); c4av_1=$(x python3 ../scripts/mode_policy.py); mp=$(jn "$c4av_0" "$c4av_1"); sed 's/^/   /' <<<"$mp"; exok && stpin "$c4av_0" "$c4av_1" && grep -q "MODE POLICY SELF-TEST.*PASS" <<<"$mp" && grep -q "not cleared by their named mode: none" <<<"$mp" || fail=1   # v0+42   # v0+47 x/exok   # v0+48 split + stpin
echo "4aw the blind nudge: S1 path at 40 digits, 1-32x sweep, leave-one-out (v0+43):"; c4aw_0=$(x python3 ../scripts/blind_sweep.py --self-test); c4aw_1=$(x python3 ../scripts/blind_sweep.py); bs=$(jn "$c4aw_0" "$c4aw_1"); sed 's/^/   /' <<<"$bs"; exok && stpin "$c4aw_0" "$c4aw_1" && grep -q "BLIND SWEEP SELF-TEST.*PASS" <<<"$bs" && grep -q "leave-one-out (fixed): covered 5/6 · missed: v5 S1" <<<"$bs" || fail=1   # v0+43   # v0+47 x/exok   # v0+48 split + stpin
echo "4ax one planted fault per gate script, scored by gate line (v0+44):"; c4ax_0=$(x python3 ../scripts/mutate_gate.py --self-test); c4ax_1=$(x python3 ../scripts/mutate_gate.py); mg=$(jn "$c4ax_0" "$c4ax_1"); sed 's/^/   /' <<<"$mg"; exok && stpin "$c4ax_0" "$c4ax_1" && grep -q "MUTATE GATE SELF-TEST: PASS" <<<"$mg" && grep -q "^MUTATE GATE (v0+44):" <<<"$mg" || fail=1   # v0+44   # v0+47 x/exok   # v0+48 split + stpin
echo "4ay check_clean: a record list that loses its last entry must be caught (v0+44; was a silent mutant):"; sh=$(x python3 ../scripts/check_clean.py --self-test-shorter | tail -1); echo "   $sh"; exok && grep -q "PASS (caught)" <<<"$sh" || fail=1   # v0+44   # v0+47 x/exok
echo "4az a second planted fault per gate script, in its verdict code (v0+45):"; m2=$(x python3 ../scripts/mutate_gate.py --second); sed 's/^/   /' <<<"$m2"; exok && grep -q "^MUTATE GATE 2nd (v0+45):" <<<"$m2" || fail=1   # v0+45   # v0+47 x/exok
echo "4ba the verdict self-test, run by the gate on a log rebuilt from records/verdicts.txt (v0+46):"; fx=$(mktemp); vf=$(x python3 ../scripts/check_clean.py --fixture-log "$fx"; x python3 ../scripts/check_clean.py --verdicts "$fx"; python3 ../scripts/check_clean.py --self-test-verdict "$fx"; echo "SELF-TEST exit code $?"); rm -f "$fx"; sed 's/^/   /' <<<"$vf"; exok && grep -q "^VERDICTS: PASS" <<<"$vf" && grep -q "SELF-TEST (one verdict flipped): PASS (caught)" <<<"$vf" && grep -q "SELF-TEST exit code 0$" <<<"$vf" || fail=1   # v0+46 (exit code read too: the v0+45 fault there flips only sys.exit)   # v0+47 x/exok
echo "4bb the second faults after this turn's fixes, refound by their comparison text (v0+46):"; m3=$(x python3 ../scripts/mutate_gate.py --refix); sed 's/^/   /' <<<"$m3"; exok && grep -q "^MUTATE GATE 2nd after fixes (v0+46): CAUGHT 13 · NO SITE 3 of 16 · reached 13 of 13$" <<<"$m3" || fail=1   # v0+46   # v0+47 x/exok
echo "4bc exit paths and two full mutation scores (v0+47):"; m4=$(x python3 ../scripts/mutate_gate.py --exit); sed 's/^/   /' <<<"$m4"; exok && grep -q "^EXIT PATH last sys.exit (v0+47): reached 7 of 16 · v0+46 gate on the reached: SILENT 7 · v0+47 gate on the reached: CAUGHT 7$" <<<"$m4" && grep -q "^EXIT PATH every reached sys.exit (v0+47): 47 calls · reached 28 · CAUGHT 28$" <<<"$m4" && grep -q "^MUTATION SCORE superseded.py: first run 11 of 13 · after fixes 13 of 13 · equivalent 0$" <<<"$m4" && grep -q "^MUTATION SCORE variant_verdict.py: first run 9 of 14 · after fixes 15 of 15 · equivalent 0$" <<<"$m4" || fail=1   # v0+47
echo "4bd the exit-code wrapper makes noise on a known-bad (v0+47):"; wk=$(x python3 -c "import sys; print('ran'); sys.exit(3)" | tail -1); if exok; then wb=quiet; else wb=caught; fi; exok && wc=cleared || wc=stuck; echo "   known-bad exit 3: captured \"$wk\" · exok $wb · then $wc"; [ "$wk" = "EXIT 3 from -c import sys; print('ran'); sys.exit(3)" ] && [ "$wb" = caught ] && [ "$wc" = cleared ] || fail=1   # v0+47
echo "4be the argument-swap fault and three kinds of break (v0+48):"; m5=$(x python3 ../scripts/mutate_gate.py --kinds); sed 's/^/   /' <<<"$m5"; exok && grep -qxF "SWAP FAULT (v0+48): 15 pooled scripts · v0+47 gate: CAUGHT 5 · VISIBLE 10 · v0+48 gate: CAUGHT 15" <<<"$m5" && grep -qxF "KINDS superseded.py arithmetic: first run 4 of 6 · after fixes 5 of 5 non-equivalent (1 equivalent) · code under test" <<<"$m5" && grep -qxF "KINDS superseded.py constant: first run 2 of 4 · after fixes 2 of 2 non-equivalent (2 equivalent) · code under test" <<<"$m5" && grep -qxF "KINDS superseded.py logic: first run 6 of 7 · after fixes 7 of 7 non-equivalent (0 equivalent) · code under test" <<<"$m5" && grep -qxF "KINDS variant_verdict.py arithmetic: first run 13 of 20 · after fixes 20 of 20 non-equivalent (0 equivalent) · code under test" <<<"$m5" && grep -qxF "KINDS variant_verdict.py constant: first run 9 of 34 · after fixes 31 of 31 non-equivalent (3 equivalent) · code under test" <<<"$m5" && grep -qxF "KINDS variant_verdict.py logic: first run 3 of 3 · after fixes 3 of 3 non-equivalent (0 equivalent) · code under test" <<<"$m5" || fail=1   # v0+48
echo "4bf four kinds of break in four scripts, marked automatically (v0+49):"; m6=$(x python3 ../scripts/mutate_gate.py --kinds2); sed 's/^/   /' <<<"$m6"; exok && grep -qxF "KINDS2 drift_screen.py: marks T 506 · N 135 · code 133 · code under test caught: first run 79/134 (real gaps 35) · after fixes 113/133 · equivalent 20 · real gaps 0" <<<"$m6" && grep -qxF "KINDS2 norms.py: marks T 50 · N 0 · code 22 · code under test caught: first run 19/22 (real gaps 2) · after fixes 21/22 · equivalent 1 · real gaps 0" <<<"$m6" && grep -qxF "KINDS2 superseded.py: marks T 28 · N 0 · code 23 · code under test caught: first run 17/23 (real gaps 3) · after fixes 20/23 · equivalent 3 · real gaps 0" <<<"$m6" && grep -qxF "KINDS2 variant_verdict.py: marks T 348 · N 0 · code 59 · code under test caught: first run 55/59 (real gaps 0) · after fixes 55/59 · equivalent 4 · real gaps 0" <<<"$m6" || fail=1   # v0+49
echo "4ac every results file carries its ramp step (v0+22):"; lab=$(x python3 ../scripts/check_clean.py --labels; x python3 ../scripts/check_clean.py --self-test-labels | tail -1); sed 's/^/   /' <<<"$lab"; exok && grep -q "LABELS: PASS" <<<"$lab" && grep -q "PASS (caught)" <<<"$lab" || fail=1   # v0+22   # v0+47 x/exok
echo "4ad the five-level producer is in the repo and reproduces the committed records exactly (v0+23):"
for c5 in tr9:results-v0p14-five9 gentle:results-v0p15-five-gentle p3:results-v0p16-five; do cs=${c5%%:*}; rf=${c5#*:}; python3 ../tests/five_level.py $cs /tmp/f5_$$.json > /dev/null; if python3 -c "
import json,sys
a,b=json.load(open(sys.argv[1])),json.load(open(sys.argv[2]))
def leaves(x,p=''):
    if isinstance(x,dict):
        for k,v in x.items(): yield from leaves(v,p+'.'+k)
    elif isinstance(x,list):
        for i,v in enumerate(x): yield from leaves(v,p+'[%d]'%i)
    else: yield p,x
A,B=dict(leaves(a)),dict(leaves(b)); sys.exit(0 if A.keys()==B.keys() and all(abs(A[k]-B[k])<=1e-14+1e-15*max(abs(A[k]),abs(B[k])) for k in A) else 1)" /tmp/f5_$$.json ../records/$rf.json; then echo "   $cs: equal to $rf within the exact class"; else echo "   $cs: DIFFERS from $rf"; fail=1; fi; done; rm -f /tmp/f5_$$.json   # v0+23
echo "4ae machine harvest classifier (v0+23):"; mh=$(x python3 ../scripts/machines.py --self-test); echo "   $mh"; exok && grep -q "PASS (caught)" <<<"$mh" || fail=1   # v0+23 (v0+24b: CLEAN FAIL also counts)   # v0+47 x/exok
echo "4af no harvested runner since the pin disagrees (v0+24):"; mc=$(x python3 ../scripts/machines.py --check; x python3 ../scripts/machines.py --self-test-check | tail -1); sed 's/^/   /' <<<"$mc"; exok && grep -q "MACHINES CHECK: PASS" <<<"$mc" && grep -q "PASS (caught)" <<<"$mc" || fail=1   # v0+24   # v0+47 x/exok
echo "4ag re-score table classifier (v0+24):"; rt=$(python3 ../tests/rescore_table.py --self-test); echo "   $rt"; grep -q "PASS (all three classified)" <<<"$rt" || fail=1   # v0+24
echo "4ah verdict-margin instrument and CI watcher (v0+25):"; mt=$(x python3 ../tests/margins.py --self-test; x python3 ../scripts/ci_watch.py --self-test); sed 's/^/   /' <<<"$mt"; exok && grep -q "PASS (all four classified)" <<<"$mt" && grep -q "PASS (caught)" <<<"$mt" || fail=1   # v0+25   # v0+47 x/exok
echo "4ai every known-bad at 1x and 16x (v0+29):"; c4ai_0=$(x python3 ../scripts/known_bad_steps.py --self-test); c4ai_1=$(x python3 ../scripts/known_bad_steps.py); kb=$(jn "$c4ai_0" "$c4ai_1"); sed 's/^/   /' <<<"$kb"; exok && stpin "$c4ai_0" "$c4ai_1" && grep -q "PASS (flip and missing caught)" <<<"$kb" && grep -q "KNOWN-BAD STEPS: PASS" <<<"$kb" && ! grep -q "<-- DIFFERS" <<<"$kb" && grep -qF "(26 known-bads in 19 scorers at 1x and 16x; 0 differ" <<<"$kb" || fail=1   # v0+29   # v0+46 pin   # v0+47 x/exok   # v0+48 split + stpin
echo "4m the fast gate is a true subset and covers every known-bad:"; fg=$(bash ../scripts/check_fast.sh --coverage-only); rcf=$?; sed 's/^/   /' <<<"$fg"; [ $rcf = 0 ] || fail=1   # v0+8
rm -f /tmp/ax_$$.lean Dot.olean Dot.ilean; [ $fail = 0 ] && echo "GATE: PASS" || { echo "GATE: FAIL"; exit 1; }
