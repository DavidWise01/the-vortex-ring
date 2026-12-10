# Calls for v0+14 (2026-12-10), written before any run
Flagged before building (CONTINUANCE: flag, then commit):
- My v0+13 recommendation 1 said "about 55 min, or resume from the saved t = 0.45 state". Both wrong. No gentle state at
  t = 0.45 was saved (only t = 0.6), and a 768 run cannot resume from a 512 state anyway. Cost scales as N^3 here
  (cells x steps), so 768 is ~3.4 x 1471 s ~ 80+ min, not 55. Retracted; run from t = 0 and saved every 0.025 from now on.
- My v0+13 claim "lengths at t = 0.35-0.375 sit at the cap" rests on a known-bad that hit a WALL (z clipped at 0), not the
  window edge. The window is +-0.12, so the real cap is 0.24, and 0.119-0.134 is under it. The right test is whether the
  half-max run touches the window edge or a wall. Re-checked below with a meter that reports it; TRACK 108 may fall.
- Recommendation 2, cheaper: halving dt on gentle 384 alone answers it. Gentle 512 already steps finer than 384. If 384 does
  not move at dt/2, neither grid's time error explains a 13% gap. Only if 384 moves is 512 at dt/2 needed.

## 1. Gentle 768
- A1 gentle 768 reads thicker than gentle 512 at t = 0.475-0.50 (finer keeps reading thicker). ~55%
- A2 gentle 768 within 10% of gentle 512 at every sample to t = 0.50. ~50%
- A3 its exponential rate on 0.35-0.60 is below 5.62 (the falling trend on gentle grids continues). ~50%
- A4 same three T* rules: no T*. ~75%
## 2. Half the time step
- D1 gentle 384 at dt/2 is within 2% of gentle 384 at dt at every sample: the 384-512 gap is space, not time. ~75%
## 3. Wider length window
- W0 new meter (window +-0.25, contiguous half-max run around the steepest point, reports whether either end was
  found) reads known sheets of along-extent 0.04-0.17 within 10%, and flags a sheet with no end mid-can. ~80%
- W1 the t = 0.35-0.375 lengths were NOT at the window: with the wider window they read within 10% of the old values. ~55%
- W2 with 7 points (0.35-0.50) on gentle 768 and gentle 384, length still shrinks slower than thickness (ratio < 0.9). ~55%

## Scored after the runs (appended; nothing above changed)
Runs: gentle 384 rerun with snapshots (reproduces v0+12 log exactly), gentle 384 at dt/2, gentle 512 rerun with snapshots
(reproduces v0+13 exactly), gentle 768 (cells at the sheet 0.00031 x 0.00039, 5864 s with the CPU shared). Snapshots of
E and Gamma every 0.025 from t = 0.3: /home/claude/states/snap_{g384,g384h,g512,g768}/.
- A1 HIT (LIT). 768 reads thicker than 512 at 0.475 / 0.50: +10.6% / +17.9%.
- A2 MISS (DEAD). +17.9% at 0.50; +9.1% at 0.45. And at t = 0.35, +70%: on 768 the thin sheet has not yet formed,
  the meter reads the earlier feature (0.0177). The thin sheet appears between 0.35 and 0.375 on 768.
- A3 MISS as written (DEAD). Rule window 0.35-0.60 gives 6.04 on 768 — but that window includes the t = 0.35 sample of
  a different feature. On 0.375-0.60, where all three grids read the same sheet: 5.74 / 5.48 / 5.00 (384 / 512 / 768).
  The rate falls with every refinement there. The call as written missed; the trend it guessed at is real (AMBER).
- A4 HIT (LIT). Same three T* rules on 768: power law runs to the scan edge, exponential better. No T*.
- D1 HIT (LIT). 384 at dt/2 vs dt: logged values identical; whole fields differ by 1.8e-9 of the peak at t = 0.6.
  The 384-512-768 gaps are space resolution, not time. 512 at dt/2 skipped as redundant (saves ~25 min).
- W0 HIT (LIT). Known sheets of along-extent 0.042 / 0.100 / 0.167 to 0.2% (0.167 is past the old window's reach);
  a sheet with no end flagged (1 end). Thin sheets on the 512 grid: old thickness 0.7% / 1.1% off, so the 1e-4 step
  of the old thickness meter is not a real error; a 5e-6 re-read is no better (2.2%).
- W1 MISS (DEAD). Half right: no length was ever at the window (both ends found at every sample, every grid), so
  v0+13's "cap" story is retracted. But the new lengths are NOT within 10% of the old: they are ~half. The old meter
  joined a neighbouring strip (graveyard: the-ruler-that-measured-two-sheets).
- W2 HIT (AMBER). Contiguous length shrinks slower than thickness on all three grids: length rate / thickness rate on
  0.375-0.50 = 0.39 / 0.45 / 0.62. But the ratio RISES toward 1 with refinement, and the aspect at 0.50 falls
  (11.2 / 9.6 / 7.7). The flattening weakens the finer we look.
