# Calls · analytical cubit · v0+12 · 2026-12-15 (appended; v0 to v0+11 untouched)

## Rec 1 · localize the gap (2×2 25.31 vs five-level 28.75, ≈ 6800·J_off)
"Hum off in the gradient turns only": tunnelling t = 0 during the gradient turns, so J_off = 0 there; the ramps and
holds are unchanged. In the 2×2 model the same switch gives the push-only fold, 6.39.
My reasoning before the run: during the turns the five-level and 2×2 should agree (the five-level's S energy IS −J_off,
and the push coupling is reduced only by (√2t/ε)² ≈ 1e-7). So the gap should live in the ramps.
"Hum off during the ramps" has no clean meaning, since the ramp IS the exchange. The ramp side is tested by the model
instead (below).

Non-adiabatic term: a 2×2 in the adiabatic basis can't hold the S̃ ↔ S̃' coupling θ̇ (it goes to the third level).
Its leading effect on S̃ is a second-order energy shift **−θ̇²/Δ**, with θ the singlet mixing angle and
Δ = √(ε² + 8t²) the singlet splitting. That shift is added to the 2×2 during the ramps. The exact reference is a 3-level
model {S(1,1), S(0,2), T0} (T± decouple at Bz = 0).

| id | call | scored by |
|----|------|-----------|
| G0 | Instrument: the exact 3-level model reproduces the five-level fold 28.75 ± 0.3 | 3-level vs record |
| G1 | Five-level, hum off in the turns only: fold = 6.39 + 3.44 ± 1 (the gap SURVIVES, so it lives outside the turns) | five-level |
| G2 | 2×2 + the non-adiabatic shift reproduces 28.75 within ±2% (closes the gap) | 2×2 vs five-level |
| G3 | KNOWN-BAD: the shift with the WRONG sign (+θ̇²/Δ) must move the 2×2 peak further from 28.75 than 25.31 does | must make noise |

## Rec 2 · park further still
Five-level fold scans at ε_off −16000 and −32000 (holds re-solved). Fit from v0+11 (push 6.6 + hum 22.2 × 4000/|ε|):
−16000 → 12.15, −32000 → 9.38.
Rule for the new default, written now: the most negative ε_off whose leak ≤ 2e-4 AND whose peak P beats the next-closer
point by ≥ 5e-5.

| id | call | scored by |
|----|------|-----------|
| D1 | Fold at −16000 = 12.15 ± 1.5 | five-level |
| D2 | Fold at −32000 = 9.38 ± 1.5 | five-level |
| D3 | The gain saturates: P(−32000) − P(−16000) < 5e-5 | five-level |
| D4 | Leak at −32000 ≤ 2e-4 (the same 6-unit ramp now sweeps 8× the range) | five-level |
| D5 | The default rule picks −16000 | rule |

## Rec 3 · Lean: the cross term is bilinear
| id | call | scored by |
|----|------|-----------|
| L41 | cross(a + b, c) = cross(a, c) + cross(b, c), and in the second slot too, for all integer vectors | omega |
| L42 | Exact split: cross(p + h, p' + h') = cross(p, p') + cross(h, h') + [cross(p, h') + cross(h, p')] | from L41 |
| L43 | On KnownBad12's own vectors, the non-additive part equals the two mixed terms (decide) | decide |
| L44 | KNOWN-BAD: the mixed terms vanish there; and the cross term is symmetric. Both FALSE | exactly 2 errors |

## Second round (written after G0 failed, before re-measuring)
G0 failed as an instrument: the 3-level peak was 27.48 and the five-level 28.75. Re-examined: the two models give IDENTICAL P at the
same f (0.99438, 0.998953 and 0.999286 at f = 0, 20, 28.75). They pick different peaks because the top of P(f) is flat and **rippled**
(a fine 0.25-step scan of the exact model: ripple rms 2.95e-5; quadratic-envelope vertex 27.56). So "peak f", found as the argmax of a
2-step grid plus a ±1 refine, lands on whichever ripple crest is nearest. Since v0+9 my fold numbers have carried that error, ~±1.3.
**New estimator, set before use:** fold = vertex of a quadratic least-squares fit over the grid points within ±10 of the grid argmax.
It reuses every recorded scan; the 2×2 scans are recomputed on the same 2-unit grid for a like-for-like comparison.

| id | call | scored by |
|----|------|-----------|
| R0 | Instrument: on the fine exact scan, the estimator applied to its 2-unit subsample gives 27.56 ± 0.3 (the fine-scan vertex) | estimator |
| R1 | Robust five-level fold at −4000 vs robust 2×2 + non-adiabatic shift: within 2% | estimator |
| R2 | Robust gap (five-level − projected 2×2 without the shift) < 3.44: part of the old gap was the estimator | estimator |
| R3 | Robust drop −4000 → −8000 within 9.5 ± 2.5 (H1 re-measured) | estimator |
| R4 | KNOWN-BAD: the same fit on a window that excludes the top (f ≤ 14 only) must miss the vertex by > 5 | must make noise |

## Third round (written after R4 went silent, before R4b and G0b ran)
R4 was silent: the parabola fitted to f ≤ 14 alone still lands at 26.09, because P(f) is close to a parabola. Its premise was wrong;
the estimator is robust to the window. Replacements:
| id | call | scored by |
|----|------|-----------|
| R4b | KNOWN-BAD: shift the recorded scan's f axis by +5; the vertex must move by 5.00 ± 0.05 (the estimator responds to the data) | must make noise |
| G0b | Instrument, replacing G0: the robust vertices of the exact 3-level fine scan and the five-level scan agree within 0.3 | estimator |

## Scores (appended after the runs)
| id | score | measured |
|----|-------|----------|
| G0 | DEAD (argmax) | 3-level 27.48 vs five-level 28.75 by argmax: ripple crests, not physics. The models are identical point for point |
| G0b | PASS | robust: 3-level 27.50 vs five-level 27.52 |
| G1 | DEAD | five-level with the hum off in the turns: robust fold 6.78 (argmax 5.80), against 9.83 if the gap lived in the ramps. Removing the turn hum removes the gap |
| G2 | DEAD (argmax) / R1 LIT | 2×2 + non-adiabatic shift: argmax 27.31 vs 28.75 (DEAD at ±2%); robust 27.38 vs 27.52 (**LIT, 0.5%**) |
| G3 | PASS | wrong-sign shift: 23.37, made noise |
| R0 | PASS | estimator on a 2-unit subsample: 27.52 vs fine-scan 27.50 |
| R2 | LIT | robust gap without the shift: 2.14, not 3.44 |
| R3 | LIT | robust drop −4000 → −8000: 10.11 (called 9.5 ± 2.5; argmax said 11.08) |
| R4 | DEAD (silent known-bad) | the estimator is robust to the window (26.09); replaced by R4b |
| R4b | PASS | f axis shifted +5: vertex moved 5.000 |
| D1 | LIT | −16000: argmax 12.47 / robust **12.15** (the v0+11 fit said 12.15) |
| D2 | LIT | −32000: argmax 10.07 / robust 9.43 (fit 9.38) |
| D3 | LIT, within ripple | P: −8000 0.99959, −16000 0.99972, −32000 0.99975. The last gain (3.7e-5) is the size of the ripple (3e-5) |
| D4 | LIT | leak ≈ 1.0–1.1e-4 at every ε_off |
| D5 | LIT | the rule picks **ε_off = −16000** as the new default |
| L41–L43 | LIT | cross_add_left/right, cross_split, kb12_gap; propext / Quot.sound only |
| L44 | PASS | KnownBad13: mixed terms vanish ✗, cross symmetric ✗ |
**Mechanism (AMBER, two tests agree):** the gap disappears when the turn hum is off (G1) AND when the ramps' non-adiabatic phase is
added to the 2×2 (R1). It is the **mixed second-order term** of the ramps' non-adiabatic phase with the turns' hum, which is why it
scales with J_off. In Lean, a mixed term is exactly the part of a second-order term that fails to add.
**Re-measured, not retracted:** every fold from v0+9 to v0+11 was an argmax on a rippled top (±1.3). The robust values are 27.52 (−4000),
17.41 (−8000), 46.35 (−2000). Every earlier LIT/DEAD keeps its stamp under the robust values (H1: 10.11 is still in 9.5 ± 2.5;
P1: 25.38 vs 27.52 is still more than 5% off).
