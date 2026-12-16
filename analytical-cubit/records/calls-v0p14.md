# Calls · analytical cubit · v0+14 · 2026-12-16 (appended; v0 to v0+13 untouched)
Default ε_off is −16000 (v0+12 D5). Exact 3-level model (identical to the five-level, v0+12 G0b), holds re-solved for each ramp time.

## Rec 1 · attack the ripple at its root: longer soft-landing ramps
Ramp time T_R ∈ {6 (now), 9, 12, 18}, same soft-landing shape. Ripple amplitude by a sinusoid fit to a 200-point micro-scan near the
fold. Scaling argument, before any run: the detour amplitude needs one excitation and one return, each ∝ 1/T_R, and it interferes with
the main path (amplitude ~1), so **ripple ∝ T_R⁻²**.
Cost, recorded: the sequence gets 6 ramps longer (+6·ΔT_R of ≈ 1600 units of gradient time), and each five-level run gets
6·ΔT_R/0.001 more steps.

| id | call | scored by |
|----|------|-----------|
| A1 | Log-log slope of amplitude vs T_R (6 → 18) lies in [−2.5, −1.5] | 3-level |
| A2 | T_R = 12 brings the amplitude below 1.0e-5 (from 2.4e-5) | 3-level |
| A3 | The fold's P (quadratic-fit value at the vertex) at T_R = 12 is no worse than at T_R = 6 by more than the floor | 3-level |
| A4 | KNOWN-BAD: T_R = 3 must RAISE the amplitude above 4.8e-5 (2 × the T_R = 6 value) | must make noise |

## Rec 2 · the noise floor as a scorer rule
Rule (tests/floor.py), set before use: a comparison of two peak P values, each carrying ripple amplitude A_a and A_b, is a **TIE**
unless |ΔP| > A_a + A_b (each value can sit anywhere within ± its own ripple). Above that it is LIT or DEAD as called.
Ripple amplitudes needed: −8000 and −32000 (micro-scans); −4000 (4.0e-5) and −16000 (2.4e-5) from v0+13.

| id | call | scored by |
|----|------|-----------|
| F1 | v0+12 D3 (−16000 → −32000, ΔP = 3.7e-5) comes out a TIE | rule |
| F2 | v0+11 H2 (−4000 → −8000, ΔP = 2.9e-4) stays LIT | rule |
| F3 | KNOWN-BAD: ΔP = 0 must return TIE, and ΔP = 10 × (A_a + A_b) must return LIT (the rule can say both) | must make noise |

## Rec 3 · Lean: the detour's phase is k·Δ·f
Integer model: a path spans a list of turns. Shortening each spanned turn by f changes the path's phase by −(number of spanned turns)·Δ·f.

| id | call | scored by |
|----|------|-----------|
| L49 | For EVERY list of turn lengths: Σ(L_i − f) = ΣL_i − length·f (induction) | induction + omega |
| L50 | Hence the phase Δ·Σ changes by exactly −k·Δ·f, k = number of spanned turns, for every Δ, f | from L49 |
| L51 | On the sequence's own cut patterns, the detour's k: both middle turns 2 · π-turn only 1 · outer turns only 0 | decide |
| L52 | KNOWN-BAD: k = 1 for the two-middle-turn path; and cutting the outer turns changes the detour's phase. Both FALSE | exactly 2 errors |

## Second round (written after A1–A4 ran, before this ran)
The 3-level scan found the best P at T_R = 9 (0.999728) with ripple 2.3e-6: a candidate new default, NOT called above.
Before adopting it, one five-level check at ε_off −16000, T_R 9 (2-unit fold grid, robust vertex):
| id | call | scored by |
|----|------|-----------|
| A5 | Five-level robust fold at T_R 9 within 0.3 of the 3-level 13.09 | five-level |
| A6 | Five-level P at the vertex beats T_R 6's (0.999673) by more than the floor (2.4e-5 + 2.3e-6), by the v0+14 rule | five-level + rule |
| A7 | Leak after BB1 at the T_R 9 vertex ≤ 2e-4 | five-level |
If A5–A7 all LIT, the default becomes (ε_off −16000, T_R 9).

## Scores (appended after the runs)
| id | score | measured |
|----|-------|----------|
| A1 | DEAD | log-log slope **−3.86**, not −2: a smooth ramp suppresses the detour much faster than a power of 1/T_R |
| A2 | LIT | T_R 12: 1.8e-6 (T_R 6: 2.4e-5) |
| A3 | LIT | P at the vertex: T_R 12 0.999687 vs T_R 6 0.999673 |
| A4 | PASS | T_R 3: 6.3e-4, made noise |
| A5 | LIT | five-level T_R 9 fold 13.089 vs 3-level 13.09 |
| A6 | LIT | five-level P 0.999728 vs 0.999673: +5.5e-5 > floor 2.6e-5 (the rule) |
| A7 | LIT | leak 4.8e-5 |
| F1 | LIT | v0+12 D3 → TIE (ΔP 3.7e-5 ≤ floor 4.6e-5) |
| F2 | LIT | v0+11 H2 → LIT (ΔP 2.9e-4 > floor 7.0e-5) |
| F3 | PASS | the rule returns TIE for 0 and LIT for 10× floor |
| L49–L51 | LIT | sum_shorten (induction), phase_shift, rates; propext / Quot.sound only |
| L52 | PASS | KnownBad15: k = 1 ✗, outer turns count ✗ |
**The trade (ε_off −16000):** T_R 6 → 9 cuts the ripple 10× (2.4e-5 → 2.3e-6) and raises P (0.999673 → 0.999728) for +18 sequence
units (+1.1%) and +50% ramp simulation steps. Past T_R 9 the fold grows (13.1 → 16.3) and P FALLS (0.999564 at 18): longer ramps give the
push more time. **New default: ε_off −16000, T_R 9** (A5–A7, all LIT).
**Floor amplitudes at T_R 6:** −4000 4.0e-5 · −8000 3.1e-5 · −16000 2.4e-5 · −32000 2.2e-5. At the new default: 2.3e-6.
