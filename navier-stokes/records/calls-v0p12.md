# Calls for v0+12 (2026-12-10), written before any run
## Measured FIRST, before building anything: the sheet's normal at t = 0.6
384: (−0.68 radial, −0.73 height) · 512: (−0.66, −0.75) · 50 steepest points: radial share median 0.63, min 0.41-0.45.
The normal is DIAGONAL. My v0+11 recommendation ("mostly radial", "separate radial and height resolution, 4× the cells
across for 2× the cost") was asserted without measuring, and is wrong: radial-only refinement gains only ≈ √2 across it.
REPLACED BY: a FOCUSED static grid — crowd both directions hard around the sheet's fixed address (r ≈ 0.70, z ≈ 0.33
and 0.67; it sits there from t = 0.35 to 0.6), no regrid at all.
## 1. Resume 384 and 512 from t = 0.6 to 0.7 (saved states)
- R1 resuming reproduces the run: the first resumed sample continues smoothly (no jump vs the trend). ~90%
- R2 the thinning goes on past t = 0.6 on both grids (thinner at 0.7 than at 0.6). ~80%
## 2. Focused grids (same N, cells ≈ 3× smaller at the sheet)
- F1 focused 384 agrees with plain 512 where plain grids agreed (t ≤ 0.45) within 10%. ~70%
- F2 focused 384 and focused 512 agree within 10% to at least t = 0.50 (extending the window). ~50%
## 3. The T* test, same rules as v0+11, on the focused runs
- T1 still no T* passes the three rules. ~60%

## SCORED after the runs (appended; calls above untouched). Logs: records/focused_v0p12/
- R1 HIT: resumed 384 continues 0.0026 → 0.0025 at t = 0.625 with no jump; 512 likewise (0.0023 → 0.0020)
- R2 PARTIAL, and NOT physics: 384 thickness 0.0026 at 0.6 and 0.0026 at 0.7; 512 0.0023 → 0.0021. Both at ~2.4 cells
  across: thickness ≈ 2.4 × cell size, i.e. the meter reading the grid. The peak keeps climbing (384: 347 → 460;
  512: 366 → 489). Nothing about 0.6-0.7 thinning is readable from these grids
- F1 MISS (hard focus): cells 3.3 × 2.8 smaller at the sheet, but the path the flow travels got 2× coarser; at t = 0.35
  it read thickness 0.0206 against the plain grids' agreed 0.010 (peak 74.2 vs ≈ 79.5). Stopped at t = 0.35 to save
  ~8 min. First setting (2.35× / 2.05×) had already failed the ≥ 2.5 check
- F1 HIT (gentle focus — plain crowding kept + a narrow extra bump, 1.75× finer at the sheet, path only 1.1× coarser):
  gentle 384 vs plain 512, thickness within 9% at EVERY sample t = 0.30-0.60; peak within 1.3% throughout
  (t = 0.5: 221.2 vs 220.0; t = 0.6: 366.0 vs 365.8). Gentle 384 keeps ≥ 5 cells across the sheet to t = 0.50
- F2 MISS narrowly: gentle 256 vs gentle 384 within 10% to t = 0.475; 15% at t = 0.50 (0.0040 vs 0.0034)
- T1 HIT: same three rules — no T* passes. Trusted window 0.35-0.50: gentle 384 T* = 0.962 but one-point spread 0.298;
  plain 512 T* at the scan edge
- FIRMED: the exponential thinning rate, t 0.35-0.60: 5.91 (gentle 384) vs 5.97 (plain 512) — two different grids within
  1% (v0+11: 3.6 / 5.2 / 6.0, growing with the grid). Trusted window: 7.16 vs 7.44. AMBER: the late samples sit near
  the meter floor (~3 cells) on both
