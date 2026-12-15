#!/bin/bash
# The gate. All checks must hold, or the build fails (v0: 1-3; v0+1 2026-12-10: 2b and 4 added):
#  1. AxisSwirl.lean compiles with 0 errors and 0 warnings
#  2. KnownBad.lean (two FALSE claims) is REJECTED with exactly 2 errors   [the known-bad that must make noise]
#  3. every theorem rests on no axiom beyond propext / Quot.sound (no sorryAx, no Classical.choice, nothing invented)
set -u; cd "$(dirname "$0")/../lean"; fail=0
command -v lean >/dev/null || { echo "0 NO LEAN ON PATH: nothing can be checked"; echo "GATE: FAIL"; exit 1; }
pf=$(python3 ../tests/preflight.py ../requirements.txt); pf_rc=$?; echo "0 $pf"; [ $pf_rc = 0 ] || { echo "GATE: FAIL"; exit 1; }   # v0+6
pk=$(python3 ../tests/preflight.py ../tests/known_bad_requirements.txt); pk_rc=$?; echo "0 known-bad requirements: $pk (must fail)"; [ $pk_rc != 0 ] || fail=1   # v0+6   # v0+3: an absent compiler reported errors=0
out=$(lean -o AxisSwirl.olean AxisSwirl.lean 2>&1); e=$(grep -c ': error' <<<"$out"); w=$(grep -c ': warning' <<<"$out")
echo "1 compile: errors=$e warnings=$w"; [ "$e" = 0 ] && [ "$w" = 0 ] || fail=1
kb=$(LEAN_PATH=$PWD lean KnownBad.lean 2>&1 | grep -c ': error'); echo "2 known-bad: errors=$kb (must be 2)"; [ "$kb" = 2 ] || fail=1
kb2=$(LEAN_PATH=$PWD lean KnownBad2.lean 2>&1 | grep -c ': error'); echo "2b known-bad v0+1 (rides down, new peak, no leak, div curl = 1): errors=$kb2 (must be 4)"; [ "$kb2" = 4 ] || fail=1
kb3=$(LEAN_PATH=$PWD lean KnownBad3.lean 2>&1 | grep -c ': error'); echo "2c known-bad v0+2 (equal pulls, half step safe at the axis, axis step 1/2, do-nothing rotation): errors=$kb3 (must be 4)"; [ "$kb3" = 4 ] || fail=1   # v0+2
kb4=$(LEAN_PATH=$PWD lean KnownBad4.lean 2>&1 | grep -c ': error'); echo "2d known-bad v0+3 (1/2 as 2D step, 1/4 safe at the axis, limits add, one height neighbour): errors=$kb4 (must be 4)"; [ "$kb4" = 4 ] || fail=1   # v0+3
kb5=$(LEAN_PATH=$PWD lean KnownBad5.lean 2>&1 | grep -c ': error'); echo "2e known-bad v0+4 (bigger uneven step safe, plain conserves, flux conserves, open line conserves): errors=$kb5 (must be 4)"; [ "$kb5" = 4 ] || fail=1   # v0+4
kb6=$(LEAN_PATH=$PWD lean KnownBad6.lean 2>&1 | grep -c ': error'); echo "2f known-bad v0+5 (leaky wall keeps total, non-flux moves the step, ψ-fluxes pile up, mismatched seam): errors=$kb6 (must be 4)"; [ "$kb6" = 4 ] || fail=1   # v0+5
kb7=$(LEAN_PATH=$PWD lean KnownBad7.lean 2>&1 | grep -c ': error'); echo "2g known-bad v0+6 (generated: J1 keeps enstrophy, J1 keeps energy, J2 keeps energy, J3 keeps enstrophy): errors=$kb7 (must be 4)"; [ "$kb7" = 4 ] || fail=1   # v0+6
fresh=$(python3 ../scripts/gen_box_lean.py good | tail -n +3 > /tmp/gen_$$.txt; python3 -c "import sys;a=open('/tmp/gen_$$.txt').read().strip();b=open('AxisSwirl.lean').read();print('yes' if a in b else 'NO')"); rm -f /tmp/gen_$$.txt; echo "2h generated box proof matches its generator: $fresh (must be yes)"; [ "$fresh" = yes ] || fail=1   # v0+6
kb9=$(LEAN_PATH=$PWD lean KnownBad9.lean 2>&1 | grep -c ': error'); echo "2j known-bad v0+19 (exact steady shrink reaches 0, grid never runs out): errors=$kb9 (must be 2)"; [ "$kb9" = 2 ] || fail=1   # v0+19
kb10=$(LEAN_PATH=$PWD lean KnownBad10.lean 2>&1 | grep -c ': error'); echo "2k known-bad v0+20 (fixed window sees the speed-up in 4 steps, jump adds an extra step): errors=$kb10 (must be 2)"; [ "$kb10" = 2 ] || fail=1   # v0+20
kb11=$(LEAN_PATH=$PWD lean KnownBad11.lean 2>&1 | grep -c ': error'); echo "2l known-bad v0+21 (end time remembers the first sample, end time stable when the last reading moves): errors=$kb11 (must be 2)"; [ "$kb11" = 2 ] || fail=1   # v0+21
kb12=$(LEAN_PATH=$PWD lean KnownBad12.lean 2>&1 | grep -c ': error'); echo "2m known-bad v0+22 (86 strips fit in 426 cells, 3 strips of 4 fit in 11): errors=$kb12 (must be 2)"; [ "$kb12" = 2 ] || fail=1   # v0+22
kb13=$(LEAN_PATH=$PWD lean KnownBad13.lean 2>&1 | grep -c ': error'); echo "2n known-bad v0+23 (falling rates called rising, one blow-up law fits both windows): errors=$kb13 (must be 2)"; [ "$kb13" = 2 ] || fail=1   # v0+23
kb14=$(LEAN_PATH=$PWD lean KnownBad14.lean 2>&1 | grep -c ': error'); echo "2o known-bad v0+24 (clamp lets a value escape, decoded frame beats its own peak): errors=$kb14 (must be 2)"; [ "$kb14" = 2 ] || fail=1   # v0+24
kb15=$(LEAN_PATH=$PWD lean KnownBad15.lean 2>&1 | grep -c ': error'); echo "2p known-bad v0+25 (a hole in the wall is harmless, inner faces survive telescoping): errors=$kb15 (must be 2)"; [ "$kb15" = 2 ] || fail=1   # v0+25
kb16=$(LEAN_PATH=$PWD lean KnownBad16.lean 2>&1 | grep -c ': error'); echo "2q known-bad v0+26 (the old limiter cap is always safe, the new cap overshoots): errors=$kb16 (must be 2)"; [ "$kb16" = 2 ] || fail=1   # v0+26
kb17=$(LEAN_PATH=$PWD lean KnownBad17.lean 2>&1 | grep -c ': error'); echo "2r known-bad v0+27 (the exchange needs no walls, a flipped sign is fine): errors=$kb17 (must be 2)"; [ "$kb17" = 2 ] || fail=1   # v0+27
kb18=$(LEAN_PATH=$PWD lean KnownBad18.lean 2>&1 | grep -c ': error'); echo "2s known-bad v0+28 (a symmetric form vanishes too, RK2 shrinks): errors=$kb18 (must be 2)"; [ "$kb18" = 2 ] || fail=1   # v0+28
kb19=$(LEAN_PATH=$PWD lean KnownBad19.lean 2>&1 | grep -c ': error'); echo "2t known-bad v0+29 (a skew L never adds energy, a square sum is negative): errors=$kb19 (must be 2)"; [ "$kb19" = 2 ] || fail=1   # v0+29
kb20=$(LEAN_PATH=$PWD lean KnownBad20.lean 2>&1 | grep -c ': error'); echo "2u known-bad v0+30 (the v0+24 point form is symmetric, faces are not shared): errors=$kb20 (must be 2)"; [ "$kb20" = 2 ] || fail=1   # v0+30
kb21=$(LEAN_PATH=$PWD lean KnownBad21.lean 2>&1 | grep -c ': error'); echo "2v known-bad v0+31 (an uncentred z-coefficient is symmetric, a stretched shared face has two spacings): errors=$kb21 (must be 2)"; [ "$kb21" = 2 ] || fail=1   # v0+31
kb22=$(LEAN_PATH=$PWD lean KnownBad22.lean 2>&1 | grep -c ': error'); echo "2w known-bad v0+32 (row sums alone are enough, a square is negative): errors=$kb22 (must be 2)"; [ "$kb22" = 2 ] || fail=1   # v0+32
kb23=$(LEAN_PATH=$PWD lean KnownBad23.lean 2>&1 | grep -c ': error'); echo "2x known-bad v0+33 (a folded grid has a positive denominator, the axis has positive radius): errors=$kb23 (must be 2)"; [ "$kb23" = 2 ] || fail=1   # v0+33
kb24=$(LEAN_PATH=$PWD lean KnownBad24.lean 2>&1 | grep -c ': error'); echo "2y known-bad v0+34 (p0 alone is exact for cubics, uniform p1 is exact on stretched cells): errors=$kb24 (must be 2)"; [ "$kb24" = 2 ] || fail=1   # v0+34
kb25=$(LEAN_PATH=$PWD lean KnownBad25.lean 2>&1 | grep -c ': error'); echo "2z known-bad v0+35 (width-aware candidate exact for cubics, the denominator can drop q + s): errors=$kb25 (must be 2)"; [ "$kb25" = 2 ] || fail=1   # v0+35
kb26=$(LEAN_PATH=$PWD lean KnownBad26.lean 2>&1 | grep -c ': error'); echo "2aa known-bad v0+36 (a zero linear weight stays positive; with eps = 0 and flat data the weights normalise): errors=$kb26 (must be 2)"; [ "$kb26" = 2 ] || fail=1   # v0+36
kb27=$(LEAN_PATH=$PWD lean KnownBad27.lean 2>&1 | grep -c ': error'); echo "2ab known-bad v0+37 (blend exact with one candidate off; p0 exact for cubics): errors=$kb27 (must be 2)"; [ "$kb27" = 2 ] || fail=1   # v0+37
kb28=$(LEAN_PATH=$PWD lean KnownBad28.lean 2>&1 | grep -c ': error'); echo "2ac known-bad v0+38 (equal p1 exact for lines on Q3 cells; exact for lines implies exact for quadratics): errors=$kb28 (must be 2)"; [ "$kb28" = 2 ] || fail=1   # v0+38
kb29=$(LEAN_PATH=$PWD lean KnownBad29.lean 2>&1 | grep -c ': error'); echo "2ad known-bad v0+39 (plain energy leaks on stretched widths; K-energy neutral on stretched widths): errors=$kb29 (must be 2)"; [ "$kb29" = 2 ] || fail=1   # v0+39
kb30=$(LEAN_PATH=$PWD lean KnownBad30.lean 2>&1 | grep -c ': error'); echo "2ae known-bad v0+40 (J++ alone is psi-skew; the area cancels with a mismatched weight): errors=$kb30 (must be 2)"; [ "$kb30" = 2 ] || fail=1   # v0+40
kb31=$(LEAN_PATH=$PWD lean KnownBad31.lean 2>&1 | grep -c ': error'); echo "2af known-bad v0+41 (shift without margins; skew with the weight at the neighbour): errors=$kb31 (must be 2)"; [ "$kb31" = 2 ] || fail=1   # v0+41
kb32=$(LEAN_PATH=$PWD lean KnownBad32.lean 2>&1 | grep -c ': error'); echo "2ag known-bad v0+42 (psi-eta face term like the enstrophy one; MC never leans downwind): errors=$kb32 (must be 2)"; [ "$kb32" = 2 ] || fail=1   # v0+42
src_ax=$(grep -cE '^\s*(private\s+|protected\s+)?axiom\b' AxisSwirl.lean); echo "3a axiom lines in source: $src_ax (must be 0)"; [ "$src_ax" = 0 ] || fail=1
kb8=$(LEAN_PATH=$PWD lean KnownBad8.lean 2>&1 | grep -c ': error'); echo "2i known-bad v0+9 (leaky regrid keeps total, point copy keeps total): errors=$kb8 (must be 2)"; [ "$kb8" = 2 ] || fail=1   # v0+9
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
echo "4 the ABC flow on the periodic box (exact solution, second order, known-bad caught):"; abc=$(python3 ../tests/abc_flow.py); abc_rc=$?; sed 's/^/   /' <<<"$abc"; [ $abc_rc = 0 ] || fail=1   # v0+1: read the test's own exit code, not sed's
echo "5 friction across the radius and the height together (exact safe step, known-bad, stability bisect):"   # v0+3
ra=$(python3 ../tests/radial_axial.py); ra_rc=$?; sed 's/^/   /' <<<"$ra"; [ $ra_rc = 0 ] || fail=1
echo "6 uneven steps across and along (reciprocal-sum rule, known-bad, stability):"   # v0+4
un=$(python3 ../tests/uneven_steps.py); un_rc=$?; sed 's/^/   /' <<<"$un"; [ $un_rc = 0 ] || fail=1
echo "7 the water carrying itself (energy-neutral skew form, known-bads, steepening, friction):"   # v0+4
ca=$(python3 ../tests/carrying.py); ca_rc=$?; sed 's/^/   /' <<<"$ca"; [ $ca_rc = 0 ] || fail=1
echo "8 the swirl carried around the axis inside the can (flux form, upwind, known-bads, friction):"   # v0+5
sc=$(python3 ../tests/swirl_carry.py); sc_rc=$?; sed 's/^/   /' <<<"$sc"; [ $sc_rc = 0 ] || fail=1
echo "9 the 2D carrying term on the wrapped box (energy + enstrophy, known-bads, two vortices):"   # v0+5
bx=$(python3 ../tests/box2d.py); bx_rc=$?; sed 's/^/   /' <<<"$bx"; [ $bx_rc = 0 ] || fail=1
echo "10 shocks (shock-capturing flux, exact energy, ringing known-bad, frozen-step known-bad):"   # v0+5
sk=$(python3 ../tests/shock.py); sk_rc=$?; sed 's/^/   /' <<<"$sk"; [ $sk_rc = 0 ] || fail=1
echo "11 the swirl builds its own flow (push, symmetries, pinned leaks, known-bad, friction):"   # v0+6
sb=$(python3 ../tests/swirl_builds.py); sb_rc=$?; sed 's/^/   /' <<<"$sb"; [ $sb_rc = 0 ] || fail=1
echo "12 the matched pair (fast solve, mirror, exact total, energy only time-error, consistent push, known-bads):"   # v0+7
sm=$(python3 ../tests/swirl_matched.py); sm_rc=$?; sed 's/^/   /' <<<"$sm"; [ $sm_rc = 0 ] || fail=1
echo "13 crowded grids (identity map = uniform, crowded solve = dense, exact total, time-only energy, push known-bad, measuring tools):"   # v0+8
sh=$(python3 ../tests/sharpening.py); sh_rc=$?; sed 's/^/   /' <<<"$sh"; [ $sh_rc = 0 ] || fail=1
echo "14 inside the peak + regrid (overlap and sloped regrids keep the total, point copy does not, sheet meter on a known sheet):"   # v0+9
ip=$(python3 ../tests/inside_peak.py); ip_rc=$?; sed 's/^/   /' <<<"$ip"; [ $ip_rc = 0 ] || fail=1
echo "15 C kernels (same scheme as the Python to 1e-12, one-sign-flip known-bad, timing):"   # v0+10
cc=$(python3 ../tests/compiled.py); cc_rc=$?; sed 's/^/   /' <<<"$cc"; [ $cc_rc = 0 ] || fail=1
echo "16 swirl-energy-weighted regrid (bound holds on 30 random grid pairs, total exact, area regrid known-bad):"   # v0+10
wr=$(python3 ../tests/weighted_regrid.py); wr_rc=$?; sed 's/^/   /' <<<"$wr"; [ $wr_rc = 0 ] || fail=1
echo "17 the T* fit tool (finds a planted T* = 0.70, refuses one in a pure exponential):"   # v0+11
ts=$(python3 ../tests/tstar.py); ts_rc=$?; sed 's/^/   /' <<<"$ts"; [ $ts_rc = 0 ] || fail=1
echo "18 the gentle focused grid (cells at the sheet ≥ 1.6× finer, total exact, energy time-error only):"   # v0+12
fo=$(python3 ../tests/focused.py); fo_rc=$?; sed 's/^/   /' <<<"$fo"; [ $fo_rc = 0 ] || fail=1
echo "19 the length meter (three known sheets to 10%, a sheet with no end reads at the cap):"   # v0+13
ss=$(python3 ../tests/sheet_shape.py); ss_rc=$?; sed 's/^/   /' <<<"$ss"; [ $ss_rc = 0 ] || fail=1
echo "20 the wide, end-aware length meter (known sheets to 10% past the old window; thin sheets on the 512 grid to 3%; no-end flagged):"   # v0+14
sw=$(python3 ../tests/sheet_wide.py); sw_rc=$?; sed 's/^/   /' <<<"$sw"; [ $sw_rc = 0 ] || fail=1
echo "21 thickness against cell size (planted second-order limit found; straight, slow, growing-step and non-monotone known-bads refused):"   # v0+15
ex=$(python3 ../tests/extrapolate.py); ex_rc=$?; sed 's/^/   /' <<<"$ex"; [ $ex_rc = 0 ] || fail=1
echo "22 the sheet as one peak: full width at half depth (planted sech^2 to 2%; a step with no peak refused):"   # v0+15
fw=$(python3 ../tests/sheet_fwhm.py); fw_rc=$?; sed 's/^/   /' <<<"$fw"; [ $fw_rc = 0 ] || fail=1
echo "23 moving a state onto a finer grid (sloped remap keeps total to roundoff and width to 1%; point copy breaks the total):"   # v0+16
rs=$(python3 ../tests/resume_check.py); rs_rc=$?; sed 's/^/   /' <<<"$rs"; [ $rs_rc = 0 ] || fail=1
echo "24 the squeeze across a sheet (planted stagnation flow read at two angles; a shear with no normal stretch reads 0):"   # v0+18
sq=$(python3 ../tests/squeeze.py); sq_rc=$?; sed 's/^/   /' <<<"$sq"; [ $sq_rc = 0 ] || fail=1
echo "25 switching a term off (no swirl: the push is exactly 0, so push-only leaves the width alone and push-off = full):"   # v0+19
sb=$(python3 ../tests/switch_budget.py); sb_rc=$?; sed 's/^/   /' <<<"$sb"; [ $sb_rc = 0 ] || fail=1
echo "26 the peak meter (planted sheet read at its peak to 3%; a steep wall 0.05 away pulls the old meter off it):"   # v0+21
pm=$(python3 ../tests/peak_meter.py); pm_rc=$?; sed 's/^/   /' <<<"$pm"; [ $pm_rc = 0 ] || fail=1
echo "27 the strip counter (3 planted strips -> 3; noisy single strip -> 1; a rippled ridge -> 1 where a maxima-counter says 7):"   # v0+22
st=$(python3 ../tests/strips.py 2>&1); st_rc=$?; sed 's/^/   /' <<<"$st"; [ $st_rc = 0 ] || fail=1
lc=$(cd .. && python3 tests/lab_check.py lab.html 2>&1); echo "$lc"; [ $? = 0 ] && grep -q "known-bad (frame quietly rescaled): caught" <<<"$lc" && grep -q "lab frames: ok" <<<"$lc" || fail=1   # v0+24 gate 28
cv=$(cd .. && node tests/lab_conserve.js lab.html 2>&1); echo "$cv"; grep -q "CONSERVE TEST: PASS" <<<"$cv" && grep -q "FACE AUDIT: PASS" <<<"$cv" && grep -q "EXCHANGE: PASS" <<<"$cv" && grep -q "ARAKAWA: PASS" <<<"$cv" && grep -q "CONVERGENCE: PASS" <<<"$cv" && grep -q "34 NSD: PASS" <<<"$cv" || fail=1   # v0+25 gate 29 … v0+32 gate 34
cp5=$(cd .. && node tests/c_port.js 2>&1); echo "$cp5"; grep -q "35 C PORT: PASS" <<<"$cp5" || fail=1   # v0+33 gate 35
mg6=$(cd .. && node tests/c_mg.js 2>&1); echo "$mg6"; grep -q "36 MULTIGRID: PASS" <<<"$mg6" || fail=1   # v0+34 gate 36
lm7=$(cd .. && node tests/loss_map.js 2>&1); echo "$lm7"; grep -q "37 LOSS MAP: PASS" <<<"$lm7" || fail=1   # v0+34 gate 37
lmg8=$(cd .. && node tests/lab_mg.js 2>&1); echo "$lmg8"; grep -q "38 LAB MULTIGRID: PASS" <<<"$lmg8" || fail=1   # v0+35 gate 38
ww9=$(cd .. && node tests/weno_width.js 2>&1); echo "$ww9"; grep -q "39 WIDTH-AWARE WENO: PASS" <<<"$ww9" || fail=1   # v0+36 gate 39
wb10=$(cd .. && node tests/weno_beta.js 2>&1); echo "$wb10"; grep -q "40 WENO INDICATORS + DEFAULT: PASS" <<<"$wb10" || fail=1   # v0+37 gate 40
ed11=$(cd .. && node tests/eta_damp.js 2>&1); echo "$ed11"; grep -q "41 ETA DAMPING + RESIDUAL: PASS" <<<"$ed11" || fail=1   # v0+38 gate 41
ap12=$(cd .. && node tests/arakawa_plus.js 2>&1); echo "$ap12"; grep -q "42 ARAKAWA + CORRECTION: PASS" <<<"$ap12" || fail=1   # v0+39 gate 42
sb13=$(cd .. && node tests/split_budget.js 2>&1); echo "$sb13"; grep -q "43 SPLIT BUDGET: PASS" <<<"$sb13" || fail=1   # v0+40 gate 43
cp14=$(cd .. && node tests/c_port41.js 2>&1); echo "$cp14"; grep -q "44 C PORT, HONEST SCHEME: PASS" <<<"$cp14" || fail=1   # v0+41 gate 44
sp15=$(cd .. && python3 tests/sheet_profile.py 2>&1); echo "$sp15"; grep -q "45 SHEET PROFILE METER: PASS" <<<"$sp15" || fail=1   # v0+42 gate 45
rm -f /tmp/ax_$$.lean AxisSwirl.olean AxisSwirl.ilean; [ $fail = 0 ] && echo "GATE: PASS" || { echo "GATE: FAIL"; exit 1; }
