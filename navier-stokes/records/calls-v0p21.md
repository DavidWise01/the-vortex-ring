# Calls for v0+21 (2026-12-11), written before any re-read, run or proof
Flagged first: my estimate "0.80-0.82 at 1536 ≈ 1.5-2 h" is high. 1536 took ~52 min per 0.025 alone, so 0.02 is ~42 min
plus the 8 extra width reads. Called: under 1 h.
## 1. A peak meter: across the sheet through the point of max |eta|, along the Hessian's strongest-curvature axis
(its principal axes — the frame where the local quadratic form is diagonal, i.e. Jacobi coordinates).
Gate: a planted sheet whose steepest point is NOT at its peak (a skewed trough with a steep wall far out) must be read
at the peak by the new meter and off it by the old.
- M1 re-read on 1024 and 1536: new and old widths agree within 10% at every t <= 0.775. ~65%
- M2 at t = 0.80 on 1536 the peak-meter width is > 10% WIDER than the old 0.001685 (the old read a thinner side strip). ~55%
- M3 the late fit (0.70-0.80, 1536) with the peak meter: T* moves by > 0.02 or the exponential wins. ~55%
## 2. 1536 from 0.80 to 0.82, width at the peak every 0.0025
- C1 the width at 0.8025 and 0.805 is > 60% of its 0.80 value (no plunge): a collapse at 0.803 is DEAD. ~75%
- C2 run under 1 h. ~65%
## 3. Lean: a single last drop decides a straight-line end-time
Model (NOT the power-law fit): end time from the last two samples, t_n + w_n·Δ/(w_{n-1} - w_n). If the last drop
d ≥ k·w_n, that end time is at most Δ/k past the last sample, whatever came before. Known-bad: "the end time ignores
the last point" must fail.
- L1 compiles, 0 outside the basics, known-bad 2 errors. ~85%

## Scored (appended; nothing above changed)
Peak meter: gate step 26 — a planted sheet read at its peak (1.4% off) while a steep wall 0.05 away pulls the old meter
off it. Re-reads of every 768 / 1024 / 1536 snapshot: records/peak_v0p21/.
- M1 HIT (LIT). New vs old within 10% at every t ≤ 0.775 on 1024 and 1536 (largest gap −6.6%, 1536 at 0.725).
- M2 HIT (LIT). 1536 at 0.80: peak width 0.002318 vs old 0.001685 (+38%). The old meter read a side strip.
- M3 HIT (LIT). Late window 0.70-0.80 at the peak: on the best series T* = 0.853 but one dropped point moves it 1.95
  (fails rule b); on 1024 the power law runs to the scan edge. Fixed rules, full series: none. T* = 0.803 is DEAD.
  With the peak meter the 0.70-0.80 rate is 3.52 (1536) and 4.12 (1024), not ~7: most of v0+20's "speed-up to ~7"
  was the meter sliding onto a thinner strip. The rate does rise (from ~2.7), but by ~1.4x, not ~2.6x.
- C1 HIT (LIT). 1536, 0.80 → 0.82 at the peak: 0.002318, 0.002289 (99%), 0.001548 (67%), then 0.00151, 0.00149,
  0.00146, 0.00195, 0.00201, 0.00255. Depth grows smoothly 786 → 833 (rate 2.9). No plunge at 0.803; nothing reaches 0.
- C2 HIT (LIT). 2150 s.
- L1 HIT (LIT). LastDrop compiles; KnownBad11 2 errors.
[nobody asked] The peak HOPS. At 0.805 the strongest point moves 0.017 (r 0.714 → 0.727) onto the strip the old meter
had found at 0.80 — the old meter saw the next peak ~0.005 early. At 0.815 it hops again (r 0.738). By 0.82 the lower
ring holds 8 separate local maxima above 70% of its peak: the sheet is breaking into several thin strips. Each strip
thins fast; the strongest point keeps moving between them; the depth grows smoothly.
[nobody asked] 1536 zigzag share reaches 0.06 at 0.82: 1536 is losing resolution there too.
