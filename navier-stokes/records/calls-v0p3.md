# Calls for v0+3 (2026-12-10), written before any code
## Radial + height friction together (same grid step h in r and z)
- Q1 the safe (no-new-peak) step next to the axis is 3/14. Reason: the two limits add like resistors
  in parallel, 1/κ = 1/(3/8) + 1/(1/2) = 8/3 + 2 = 14/3. ~80%
- Q2 far from the axis the safe step tends to 1/4 (plain 2D heat), and is below 1/4 at every radius. ~85%
- Q3 the safe step is smallest right at the axis (3/14), same shape as the radial-only case. ~85%
- Q4 the stability limit (no growth) is about 1/4, NOT 3/14: the axis again costs only monotonicity. ~65%
- Q5 witness: the far-away 2D step (1/4) used next to the axis makes a new valley. ~90%
- Q6 the parallel rule holds at every radius as an exact identity, not just at i = 1. ~75%

## SCORED after the runs (appended; calls above untouched)
- Q1 HIT: 3/14 exactly (Fraction arithmetic, and Lean three_fourteenths_at_the_axis)
- Q2 HIT: 15/62, 35/142 ... all < 1/4 at 2,000 radii (Lean below_one_quarter, every radius)
- Q3 HIT: min over 2,000 radii = 3/14 at i = 1 (Lean three_fourteenths_safe_everywhere)
- Q4 HIT: stability ≈ 1/4 — bisect 0.2541 on 12x12; 20x20 for 3000 steps bounded at 0.2505, grows at 0.252
- Q5 HIT: κ = 1/4 at the axis, spike in, lowest −0.1667 after one step (Lean quarter_step_makes_a_new_valley)
- Q6 HIT: exact at 2,000 radii in Fractions; proved for every integer i in Lean (parallel_rule)
