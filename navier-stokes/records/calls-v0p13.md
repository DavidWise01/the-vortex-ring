# Calls for v0+13 (2026-12-10), written before any run
## 1. Gentle 512 (third independent grid)
- G1 gentle 512 vs gentle 384 within 10% on thickness at every sample to t = 0.50. ~65%
- G2 with gentle 512 in hand, gentle 384 vs gentle 512 stays within 10% to t = 0.55 (window pushed past 0.5). ~40%
## 2. Along the sheet as well as across
- L0 the length meter is calibrated first on a known sheet of finite length (it has only been checked for "longer than
  thick" so far). ~80% it reads within 10%
- L1 from t = 0.35 to 0.5 (trusted window) length and thickness do NOT shrink at the same rate: the sheet flattens
  (length/thickness grows). ~50%
## 3. T*, same three rules, on gentle 512
- T1 no T* passes. ~65%
- T2 gentle 512's exponential rate on t 0.35-0.60 lands within 5% of gentle 384's (5.91) and plain 512's (5.97). ~55%

## Scored after the runs (appended; nothing above changed)
- G1 MISS (DEAD). Gentle 384 vs gentle 512 thickness: within 6.2% to t = 0.425, -9.1% at 0.45, -12.8% at 0.475 and 0.50.
  The finer grid reads a THICKER sheet. Trusted window for "two grids within 10%" falls back to t <= 0.45.
- G2 MISS (DEAD). Beyond 0.50 the gap is -8.6, -9.4, -3.6, -14.8% — wanders, not inside 10%.
- L0 HIT (LIT). Three known sheets, along-extent 0.0416 / 0.0666 / 0.0999: read to 0.3 / 0.2 / 0.1%. Known-bad, a sheet with
  no end: reads 0.124, at the cap, as it must. That known-bad then caught my own first L1 fit: lengths at t = 0.35
  and 0.375 (0.119-0.134) sit at the cap on every grid, so they are "no end found", not lengths. Refit on 0.40-0.50.
- L1 PARTIAL (AMBER). On 0.40-0.50 with capped samples dropped, length shrinks slower than thickness on 4 of 5 grids
  (length rate / thickness rate: gentle 512 0.58, gentle 384 0.80, plain 512 0.95, gentle 256 0.72; plain 384 1.40).
  The finest grid says it most clearly and smoothly (aspect 14.4 -> 18.9 over 0.40-0.50): the sheet is flattening.
  Five points per grid and one grid dissenting keep it AMBER.
- T1 HIT (LIT). Gentle 512, same three rules: power law runs to the scan edge (T* = 2.6), exponential has lower error.
  No T*.
- T2 MISS (DEAD). Gentle 512 rate 5.62 vs 5.91 (gentle 384, 4.9% off) and 5.97 (plain 512, 5.9% off). Needed within 5%
  of both. The rate FELL on the finer grid. v0+12's "the rate agrees across grids" reading is retracted.
