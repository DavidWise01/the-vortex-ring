# Calls for v0+11 (2026-12-10), written before any run
## The sequence of times (static crowded 256 / 384 / 512, frictionless, t to 0.6, every 0.025)
- Q1 the thickness converges (384 vs 512 within 10%) at every sample up to t = 0.50. ~55%
- Q2 between 0.50 and 0.60 the 384 and 512 thicknesses split by more than 10%. ~60%
- Q3 on the converged samples (t ≥ 0.35, after the sheet forms), a power law δ = A (T* − t)^β fits no better than a
  plain exponential δ = A e^(−λt) — i.e. the data cannot single out a finite T*. ~60%
- Q4 if a power law is fitted anyway, T* is NOT stable: it moves by more than 0.05 when one end point is dropped. ~65%
## Rule set before looking
- A T* is reported only if (a) power law beats exponential by > 2× in squared error AND (b) T* moves < 0.02 when any
  single point is dropped AND (c) 384 and 512 give T* within 0.02. Otherwise: "no T* can be read from these data".

## SCORED after the runs (appended; calls and rules above untouched). Logs: records/tstar_v0p11/
thickness (384 → 512 gap): t=0.35 +2.9% · 0.375 +5.7% · 0.40 +9.7% · 0.425 +8.6% · 0.45 0.0% · 0.475 −12.8% · 0.50 −11.1% ·
0.525 −9.1% · 0.55 −3.4% · 0.575 −3.8% · 0.60 −13.0%   (512 cells across: 11.9 at 0.35 → 4.5 at 0.50 → 2.8 at 0.60)
- Q1 MISS (narrowly): within 10% to t = 0.45; 12.8% at 0.475 and 11.1% at 0.50
- Q2 PARTIAL: past 0.45 the gap WANDERS (−13%, −11%, −9%, −3%, −4%, −13%) with no trend, as the 512 sheet falls under
  5 cells — that is the meter's resolution floor, not a clean split
- Q3 HIT: t 0.35-0.60, all three grids: the power-law fit pushes T* to the edge of its scan (no finite T* preferred);
  a plain exponential fits slightly better (sse 0.061 vs 0.070 on 384). Its rate grows with the grid: λ = 3.6 / 5.2 / 6.0
  on 256 / 384 / 512 — the late thinning RATE is not converged
- Q4 HIT: trusted window (0.35-0.45) on 512 alone gives T* = 0.637, β = 1.9, 66× better than exponential — but dropping
  one point moves T* by 0.076, and 384 on the same window gives NO finite T*. Rules (b) and (c) fail
- VERDICT BY THE RULES WRITTEN BEFORE LOOKING: no T* can be read from these data
