# Calls for v0+19 (2026-12-11), written before any run or measurement
Flagged first (STOP, FLAG, INFORM): "the flow's stretching changes it". In this solver eta = omega_theta / r, and
dividing by r absorbs vortex stretching: in inviscid axisymmetric flow, D(eta)/Dt = d_z(Gamma^2)/r^4. The two routes
are CARRYING (advection: moves eta, and by squeezing it, sharpens it) and the PUSH (the source that makes new eta).
There is no separate stretching term. The budget below splits the thinning into those two.
## 1. What sets the steady rate (1024 snapshots, 0.475-0.70)
At the trough centre write width^2 ~ depth / curvature (curvature = second derivative of eta across the sheet).
Thinning rate = carry share + push share, both computed from the solver's own two terms. Control: the two shares
must add up to the measured curvature-width rate (within 15%) — a budget that doesn't close is not reported.
- B1 the budget closes within 15% at >= 7 of 10 samples. ~55%
- B2 after t = 0.6 the CARRY share alone is within 30% of the total rate (the push only deepens; carrying thins). ~45%
- B3 the push share is NEGATIVE after 0.6 (the push widens the sheet, holding the rate down against a growing squeeze). ~45%
## 2. 0.70 -> 1.00 on 1024 and 768 together (resumed from each grid's own t = 0.70 state)
- R1 1024 runs 0.70-1.00 in under 2.5 h with 768 alongside. ~55%
- R2 the width rate over 0.80-1.00 stays within 2.0-3.5 on 1024 (steady holds). ~50%
- R3 768 and 1024 widths agree within 10% to t = 0.90. ~55%
- R4 same three T* rules on 1024 to 1.00: no T*. ~75%
## Lean (every turn from now): SteadyRate — exact steady shrink never reaches 0; floored on a grid it always does;
the measured case runs out of 3 cells at step 22 (t = 1.25). Known-bad: KnownBad9 (two false claims, 2 errors).
## 3. The held write-up: still held. "bring it" has not been said.

## Scored (appended; nothing above changed)
Lean: SteadyRate appended (184 theorems, 0 outside the basics). ✓ The known-bad caught MY error: I first wrote the false
claim "the grid is still above 0 after 60 steps" — it is TRUE (16 left; the floor version hits 0 at step 75). Fixed to
75; KnownBad9 now gives exactly 2 errors.
Item 1:
- B1 MISS (DEAD). The curvature budget (budget.py) passes its planted test (narrowing read to 1.3%; a deepening-only
  term reads 0) but does not close on the real sheet at any sample, even after following the moving centre. A
  short-step check shows why: the curvature-width itself jumps 9.3 / 23.6 / −13.6 over 0.0005 — too jittery to
  differentiate. Graveyard: the-budget-that-could-not-close.
- Replaced by switching terms off for 40 small steps (switch_budget.py, gate step 25: with no swirl the push is exactly 0).
  The two single-term rates add up to the full rate within 0.06 at all 7 samples (0.50-0.70).
- B2 HIT (AMBER). Carrying alone does the thinning: carrying-only rate is the full rate plus 0.2-0.8 at every sample.
- B3 HIT (LIT). The push WIDENS the sheet after t = 0.525: push-only rate −0.26, −0.58, −0.73, −0.67, −0.75, −0.81.
- [nobody asked] The instantaneous rate swings hard after 0.6: full 2.35, −0.02, −1.04, 5.79, −5.90 at 0.60-0.70.
  The "steady 2.7" of v0+18 is the average of a sheet that thins and thickens in pulses.
Item 2:
- R1 DEAD (stopped by me, not finished). 768 stopped at 0.875 and 1024 at 0.80 because both lost resolution.
  Grid-scale zigzag share near the peak: 768 0.027 (0.70) -> 0.065 (0.80) -> 0.117 (0.825) -> 0.37 (0.85);
  1024 0.018 (0.70) -> 0.041 (0.80). Running on past that is noise, not data.
- R2 MISS (DEAD). The steady rate did NOT hold. 1024 per-step width rate: 2.30 (0.725), 5.62 (0.75), 10.6 (0.775),
  10.5 (0.80). It accelerated.
- R3 MISS (DEAD). 768 vs 1024 width: 3.1% (0.725), 3.6% (0.75), 10.6% (0.775), 30% (0.80).
- R4 HIT under the fixed rules (LIT), with a warning. Same three rules, 0.375-0.80 on 1024: no T*. But on the late
  window alone (0.70-0.80, 5 points; NOT the pre-set window) a power law beats the exponential 4.8x with T* = 0.835;
  it fails rule (b) (spread 0.093) and rule (c) (768 says 1.125, and 768 is unresolved there). Nothing passes. The
  fixed rules start at 0.35 and so are slow to see a late change; that is noted, and the rules are NOT changed.
Item 3: still held.
