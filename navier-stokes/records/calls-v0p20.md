# Calls for v0+20 (2026-12-11), written before any run, fit or proof
## 1. 1536 from 1024 at t = 0.70, to 0.80
- A1 1536 width at 0.75 within 5% of 1024's (0.002807). ~55%
- A2 at 0.775-0.80 1536 is THINNER than 1024 (the speed-up grows with resolution: real, not a coarse-grid effect). ~45%
- A3 the 768 -> 1024 -> 1536 gap at 0.80 shrinks (|w1536-w1024| < |w1024-w768|), so a limit exists there. ~40%
- A4 1536's zigzag share stays below 0.04 to t = 0.80. ~55%
- A5 cost: under 4 h with item 2 alongside. ~40%
## 2. Pulses (1024 from t = 0.60, width every 0.005, to 0.80)
- P1 0.60-0.70: the width rate swings sign at least 3 times (the v0+19 pulses are real, not 40-step artefacts). ~65%
- P2 the swings are regular: spacing between rate peaks within ±30% of their mean. ~40%
- P3 after 0.725 the swings stop (rate stays positive) — "breathing stops" coincides with the speed-up. ~45%
## 3. Lean: what the fixed window can see
Modelled statistic (a simplification, NOT the fitted rule itself): the window's mean per-step rate. Theorem: adding
Δ to each of the last k of m+k steps raises the window total by exactly kΔ; the measured case (13 early steps at 4,
late steps at 11, threshold halfway 7.5) needs k ≥ 13 late steps to cross. Known-bad: "crosses after 4" must fail.
- L1 compiles, 0 outside the basics. ~85%
## 4. The held write-up: still held ("bring it" not said).

## Scored (appended; nothing above changed)
Runs: 1536 from 1024 at t = 0.70 (sloped remap: total to 12 digits, width −0.4%, energy −2.1e-4 relative — larger than
earlier hand-offs: the sheet is sharper), to 0.80 in 12981 s (3.6 h). Pulse run: 1024 from 0.60 to 0.80, width every
0.005 (reproduces the 0.70 width digit for digit), 5952 s alongside.
- A1 HIT (LIT, barely). 1536 at 0.75: 0.002941, +4.8% on 1024.
- A2 MISS (DEAD). 1536 is THICKER than 1024 at 0.775 (+22%) and equal at 0.80 (+0.8%).
- A3 HIT (AMBER). At 0.80 the 1024-1536 gap (0.8%) is far smaller than 768-1024 (24%). At 0.775 the three are not
  monotone (768 0.002382, 1024 0.002153, 1536 0.002629): the drop arrives at different moments on different grids.
- A4 HIT (LIT). 1536 zigzag share 0.009 / 0.012 / 0.016 / 0.025 at 0.725-0.80.
- A5 HIT (LIT). 3.6 h, under 4.
Averaged over 0.70-0.80 the width rate is 4.69 (768, unresolved), 7.16 (1024), 7.04 (1536). The two resolved grids
agree within 2% on the AVERAGE speed-up (from ~2.7 before 0.70 to ~7), not on its timing.
- P1 MISS (DEAD). At 0.005 spacing, 0.60-0.70, the rate changes sign once (0.6425), not 3+ times. Most of v0+19's
  40-step swings were faster than 0.005 — jitter at the meter's own scale, or a beat too fast to call.
- P2 MISS (DEAD). Two spikes in 0.60-0.70 (0.6375, 0.6475); nothing regular.
- P3 PARTLY (AMBER). One negative at 0.7425, none after 0.75. Mean rate 2.70 (0.60-0.70, sd 1.8), 3.97 (0.70-0.75,
  sd 3.8), 10.35 (0.75-0.80, sd 7.3). There was no regular breathing to stop; the rate simply climbs and gets noisier.
- L1 HIT (LIT). FitWindow: W1-W4 compile, 186+ theorems, 0 outside the basics; KnownBad10 gives 2 errors.
T* (fixed rules, best series 0.375-0.80, 1536 after 0.70): none — power law at the scan edge.
[nobody asked, exploratory, NOT the pre-set rules] Late window 0.70-0.80 on the 1536 series: power law beats the
exponential 150x with T* = 0.803 (β = 0.21), and one dropped point moves it only 0.016 — it would pass rules (a) and
(b). It fails (c): 1024's late window gave 0.835 (0.032 apart). And the last point is suspect: at t = 0.80 the
width meter's steepest point jumped 0.02 away from the peak (r 0.707 -> 0.726) — it is measuring a different part of
the sheet. A T* landing 0.003 past the last sample, set by one sample where the meter moved, is the signature of a
fit chasing a sudden drop, not evidence of a collapse. It is recorded, not believed.
