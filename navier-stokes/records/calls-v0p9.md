# Calls for v0+9 (2026-12-10), written before any code
## Derivation (first principles) — what a regrid CAN promise
A regrid moves each old cell's amount into new cells in proportion to overlap. Every old cell sends out exactly
what it held (its overlap fractions add to 1), so the TOTAL is kept exactly, whatever the two grids are.
Energy is a sum of SQUARES. Spreading an amount over a region and re-averaging it is an average, and the square
of an average is never more than the average of squares (the same reason a grey is less bright-energy than the
black-and-white it was mixed from). So a regrid can keep the total exactly and can only LOSE energy — never
create it — unless the two grids are the same. Exact energy across a change of grid is impossible in general.
That is the honest promise: a moving grid cannot manufacture sharpening out of regrid energy.
## 1. Look inside the peak
- S1 inside the peak lobe the steepest change sits in a thin SHEET: much longer than it is thick (length/thickness ≥ 4). ~65%
- S2 the sheet's thickness shrinks faster than the lobe's width. ~70%
- S3 at t = 0.3 (where heights agree) the sheet is resolved by ≥ 5 cells on the finest grid; by t = 0.5 it is under 3. ~60%
## 2. Moving grids, done honestly
- R1 the overlap regrid keeps the total exactly (provable in Lean for any weights whose rows add to 1). ~85%
- R2 every regrid loses energy, never gains; the loss shrinks as the grid gets finer. ~75%
- R3 known-bad: copying values point-by-point (interpolating) onto the new grid changes the total. ~90%
- R4 a grid that follows the peak (regridded every 0.05) at N = 128 matches the static crowded grid at N = 192
  or better, and two moving runs (128, 192) agree past t = 0.33. ~45%
## CORRECTION to the derivation, written BEFORE any run
"Square of an average ≤ average of squares" needs the regrid to average with the SAME weights the energy uses.
The swirl energy weights cells by 1/r³ (Σ m²/(r³W)); a regrid that keeps the total spreads by area; and the
up-and-down energy depends on a whole-can solve. So "can only lose energy" is NOT guaranteed by the argument.
R2 is therefore a real test, not a consequence. The total-keeping half of the derivation stands.

## SCORED after the runs (appended; calls above untouched). Raw logs: records/inside_peak_v0p9/
- S1 HIT from t = 0.35: length/thickness 14 (0.1416/0.0098) on static 192; at t = 0.3 only 3.8 — the sheet forms
  between t = 0.3 and 0.35. It sits at r ≈ 0.73, on the WALL side of the peak (r ≈ 0.66); ring-spin jumps by ~51 across it
- S2 HIT: thickness 0.030 → 0.0046 (×6.5 thinner) while the lobe width 0.126 → 0.042 (×3), t = 0.3 → 0.6 (static 192)
- S3 HIT: cells across the sheet: 10 / 14 (128 / 192) at t = 0.3; 2.2 / 2.4 at t = 0.5. Static grids agree on the
  thickness to t = 0.35 (0.0109 / 0.0098), not after (t = 0.5: 0.0073 / 0.0053)
- R1 HIT: overlap regrid keeps the total to 1e-16 across different grids; PROVED in Lean for any regrid whose old
  cells each send out exactly what they held (Regrid.regrid_keeps_the_total)
- R2 MISS (the correction written before the runs said it might): the flat regrid gained energy on 1 of 8 regrids
  (+3.0e-4), the sloped one on 3-4 of 8 (up to +1.2e-3). Net energy still fell (0.977-0.997 kept by t = 0.6)
- R3 HIT: point-by-point copying changes the total by 1.1%
- R4 FIRST TRY MISS, SECOND TRY PARTIAL. Flat (first-order) regrid: right after each regrid the meter finds a
  1.3-1.4-cell "sheet" — the regrid's own steps — and the peak runs AHEAD of every static grid even at t = 0.25-0.3
  (67.6 vs 62.1): the moving grid MANUFACTURED sharpening. Sloped (second-order, limited) regrid: no fake sheets,
  matches the static runs where they agree (t = 0.3: 62.4 / 62.8), and moving 128 ≈ static 192 (t = 0.4: 102.9 vs
  103.1; t = 0.5: 176.1 vs 176.2). Moving 128 vs 192 still split: 5% at t = 0.4, 12% at t = 0.5. Window ≈ 0.36
- NEW CAVEAT: on moving grids the sheet meter reads kinks left at the edges of the sloped pieces (t = 0.3: 0.012
  vs the agreed 0.030). Sheet thickness: trust static grids only
