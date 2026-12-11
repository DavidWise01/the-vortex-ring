# Calls for v0+15 (2026-12-10), written before any fit or plot
Data: gentle 256 (log only, v0+12), 384 / 512 / 768 (logs + snapshots, v0+14). Cell size h = the sheet-cell size each grid
reports (geometric mean of the r and z spacing at the sheet's address): 256 1.04e-3, 384 6.96e-4, 512 5.21e-4, 768 3.48e-4.
Flagged first: the meter steps 1e-4 in thickness. At t = 0.6 that is ~4% of a 0.0025 sheet and comparable to the
512 -> 768 step, so the late-time fits carry a reading floor that must be in the error bar, not ignored.
## 1. Thickness against cell size, at each time
Fit per time: d(h) = d0 + C h^p on 384/512/768 (three points, exact), cross-checked by the 256 point (a fourth grid the
fit did not use). "Levels off" = p > 0.5 and 256 within 10% of the fit's prediction. "Not resolved" = otherwise.
- R1 levels off at t <= 0.425 (d0 within 10% of the 768 value). ~60%
- R2 does NOT level off at t >= 0.5: p < 0.5 or the 256 check fails, so the late thickness is "not resolved". ~65%
- R3 wherever d0 is defined at t >= 0.45, d0 is THICKER than 768 by > 10% (the true late sheet thicker than any grid shows). ~45%
## 2. The second stripe
- S1 at t = 0.45 on 512 and 768 the second stripe is a separate band of steep slope roughly parallel to the main one
  (two layers), not the same sheet curling back. ~50%
- S2 the gap between the two stripes is the same on 512 and 768 within 15% (a real feature, not a grid artefact). ~65%
## 3. Gentle 1024
- G0 only if R1 and R2 say the gaps are closing at late times. Prediction: they won't, so 1024 is NOT run this turn. ~65%

## Rule change before the real fit (appended; the fit had not been run)
The gate's known-bad 2 (thickness growing straight in h, p = 1) was passed as "levels off" by the rule above. A
straight line in h DOES reach a limit, but the scheme is centred (formal order 2), so an observed order near 1 means
the grids are not yet in the asymptotic range and the limit can't be trusted. Rule changed to: 1.5 <= p <= 3, the 4th
grid within 10%, < 20% of jittered fits failing. Under BOTH the old and the new rule the real verdicts below are the
same (the 4th-grid check fails at every time where p is defined).

## Scored (appended; nothing above changed)
Flank thickness (the 10-90% meter, fine re-read), 384/512/768 + 256 check: NOT RESOLVED at every t from 0.375 to 0.60.
At 0.400 and 0.500-0.575 the steps GROW with refinement (no limit at any order); at 0.375/0.45/0.475 the 256 grid misses
the curve by 11-42%; at 0.425 and 0.60 the order is 1.41 / 0.94.
- R1 MISS (DEAD). No time levels off, not even 0.375.
- R2 HIT (LIT). Not resolved at t >= 0.5.
- R3 MISS (DEAD). Where defined (0.45, 0.475, 0.60), d0 is 6.4% / 6.8% / 24% above 768: two of three under 10%.
- S1 MISS (DEAD), and neither guess was right. The two stripes are not two layers and not a fold. Across the sheet,
  eta is a thin TROUGH (768, t = 0.45: +5, -8, -68, -149, -120, -43, -15): one sheet of concentrated vorticity with two
  steep flanks. The two |grad eta| ridges are its two sides. They run parallel for 0.16 along r, arching together.
- S2 HIT (LIT). Ridge gap 0.0060-0.0065 on 512, 0.0055-0.0060 on 768: within ~10%.
- G0 HIT (LIT). Gaps not closing on the flank meter: gentle 1024 not run (saves ~3 h).

## What S1 changed: the sheet's width, measured as ONE peak (new meter, gate step 22)
Full width at half depth of the eta trough, 384 / 512 / 768 at t = 0.60: 0.00532 / 0.00495 / 0.00460. The FINER grid
reads a THINNER sheet, opposite to the flank meter. Against cell size (records/stripe_v0p15/fwhm_extrapolation.txt):
t <= 0.45 the three grids sit within 1% of their extrapolated limit (order 3-4); 0.475 and 0.525 order 1.8 / 1.6
(asymptotic), limit 4-7% below 768; 0.50 and >= 0.55 order ~1 or none: not resolved. Same three T* rules on the width
series: no T*; exponential rates 4.30 / 4.50 / 5.05, RISING with refinement (the flank meter's 5.74 / 5.48 / 5.00 fell).
The direction of every "finer grid says" claim since v0+13 depended on which edge of the sheet was being measured.
