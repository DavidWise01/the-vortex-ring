# Calls v0+31 (2026-12-15) — the gap over time, a focused fourth grid, the z-part of L
Written BEFORE any run. Focused energy loss at t = 0.82: 0.1392 / 0.0972 / 0.0589 at N = 48 / 96 / 192 (orders 0.52, 0.72);
uniform reached 0.98 at the 192 → 384 pair.

| id | call | scored | stamp |
|----|------|--------|-------|
| F1 | focused 384 energy at 0.82 in [0.965, 0.980], above uniform 384 | 0.96835 vs 0.9676 (6845 s, one core) | LIT (narrowly) |
| F2 | focused 192 → 384 order > uniform's 0.98 | 0.897 (focused: 0.52, 0.72, 0.90) | DEAD |
| F3 | focused 384 peak at 0.82 > 400 | 468.3 (56% of the record) | LIT |
| F4 | focused 384 peak at 0.5 within 10% of 234 | 220.9 (−5.6%) | LIT |
| G1 | toy/record curve + N = 192 reference in the history panel, no errors | drawn, plus a second reference for N = 384 once it landed; 0 errors | LIT |
| G2 | live ratio at t = 0.4 below the N = 192 reference | 0.88 vs 0.90 (reference interpolated between its t = 0.3 and 0.5 points) | LIT (narrowly) |
| Z1 | Lean: z-part symmetric; full 5-point L symmetric | SymmetricZ.symmetric_z, five_point_symmetric, first try | LIT |

## What the focused fourth grid says
| t | record | focused N 48 / 96 / 192 / 384 (fraction of record) | error ratio per doubling |
|---|---|---|---|
| 0.5 | 233.9 | 0.36 / 0.58 / 0.80 / 0.94 | 1.53, 2.09, 3.58 |
| 0.7 | 567.1 | 0.15 / 0.30 / 0.50 / 0.73 | 1.21, 1.41, 1.84 |
| 0.82 | 832.8 | 0.09 / 0.19 / 0.34 / 0.56 | 1.12, 1.22, 1.50 |
- For the PEAK the focused grid is what matters: at N = 384 it reaches 94% of the record at t = 0.5 and 73% at t = 0.7,
  against 70% and 40% on the uniform 384. At t = 0.5 the error is now shrinking faster than ×2 per doubling.
- For ENERGY the focus buys almost nothing at 384 (0.9684 vs 0.9676), and its order is LOWER (0.90 vs 0.98). The energy is
  lost mostly where the focused grid is coarse, away from the sheet. That matches v0+26's finding that focusing doesn't fix the loss.
- Known-order extrapolation of energy (p = 1, finest pair): focused 0.9956, uniform 0.9989; exact 1.
Score: F1 F3 F4 G1 G2 Z1 LIT · F2 DEAD. Caught by a control: 0. By a person: 0.
