# Calls for v0+18 (2026-12-11), written before any run or measurement
## 1. 768 past t = 0.60, to 0.70 (resumed from its own t = 0.60 state; identity remap)
- S1 768's width rate over 0.60-0.70 is below its own 0.475-0.60 rate (slowing on a second grid). ~70%
- S2 768 and 1024 widths agree within 5% at every sample 0.625-0.70. ~60%
- S3 same three T* rules on 768 to 0.70: no T*. ~80%
## 2. Does the opposite ridge slow the sheet?
Squeeze = the compressive strain across the sheet, -d(u_n)/dn, with u_n the flow velocity along the sheet's normal,
averaged over the trough's half-depth width at the steepest point. Ridge = opposite-layer strength / depth (v0+17).
- Q1 the squeeze weakens over 0.45-0.70 on 1024 (its value at 0.70 below its value at 0.50). ~60%
- Q2 across samples the squeeze falls as the ridge grows: Spearman rank correlation <= -0.7 on 0.45-0.70. ~50%
- Q3 the width's thinning rate tracks the squeeze: d ln(width)/dt within 30% of -squeeze at most samples (a sheet
  thinned only by strain against diffusion would show this; a big mismatch means something else sets the rate). ~40%
Known-bad for the squeeze meter: a planted straining flow (psi = S r^2 z-type stagnation flow, known strain) must read S.
## 3. The window's verdict
- V1 written as one plain record in records/, every number traced to a file; no claim beyond this can and t <= 0.70.

## Scored (appended; nothing above changed)
Run: 768 from its own t = 0.60 state to 0.70 (identity remap exact), 1020 s.
- S1 HIT (LIT). 768 width rate 0.60-0.70: 2.85, below its 0.475-0.60 rate 3.15. 1024: 2.70 vs 3.33.
- S2 HIT (LIT). 768 vs 1024 width within 2.1-4.8% at every sample 0.60-0.70; depth within 1.7-4.6%.
- S3 HIT (LIT). Same three T* rules on 768 to 0.70: no T* (power law at the scan edge; exponential 3.68 better).
- But the step-by-step rates change the picture: on both grids the thinning rate fell from ~4.3 (t = 0.50) to a low
  at 0.60-0.625 (2.1-2.3 on 1024, 1.3-2.1 on 768), then went back UP to 2.5-3.7 over 0.65-0.70. The thinning slowed
  until t ~ 0.6 and has held roughly steady since. v0+17's "slower and slower" overstated it (retracted).
Squeeze (gate step 24: planted stagnation flow read exactly at two angles; a shear with no normal stretch reads 0):
- Q1 MISS (DEAD). 1024 squeeze 3.01 at 0.50, 2.72 at 0.575, then 3.10 / 3.55 / 5.30 / 5.96 / 6.76 at 0.60-0.70.
  It weakens to 0.575 and then more than doubles.
- Q2 MISS (DEAD). Spearman(squeeze, ridge) on 0.475-0.70 = +0.67, not <= -0.7. On 0.475-0.575 alone it is -0.90:
  while the ridge grows from 6.6% to 12.3% the squeeze does fall. After that the ridge levels at ~14% and the
  squeeze rises anyway. A mechanism for 0.475-0.575 is possible; it does not explain anything after.
- Q3 PARTLY (AMBER). Thinning rate / squeeze: 1.29, 1.37, 1.30, 1.10, 0.95, 0.72, 0.77, 0.54, 0.44, 0.40. Within 30%
  at 6 of 10 samples, but drifting steadily. Early the sheet thins FASTER than it is squeezed (the swirl's push term
  makes new eta; the sheet is not just carried). Late it thins at under half the squeeze.
[nobody asked] The sheet's normal turns ~45 degrees over 0.475-0.70 on 1024: (-0.13,-0.99) -> (-0.82,-0.57).
- V1 written: records/verdict_v0p18/VERDICT.md.
