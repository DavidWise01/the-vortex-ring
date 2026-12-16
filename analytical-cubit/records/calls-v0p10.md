# Calls · analytical cubit · v0+10 · 2026-12-15 (appended; v0 to v0+9 untouched)

## Rec 1 · fold first, then tune on the average
Fold fixed at f = 28.75 (v0+9 peak). Tune the three holds on the 8-node averaged failure, starting from the untuned
holds, Nelder–Mead, ≤ 120 evaluations (price: 120 × 8 × 0.7 s ≈ 11 min). Scored on the 20-node average.

| id | call | scored by |
|----|------|-----------|
| T4 | Total averaged failure < 0.0020 (the acceptance rule) | five-level, 20-node |
| T5 | P(δ=0) ≥ 0.9995 and recovery ≥ 96% | five-level, 20-node |
| T6 | KNOWN-BAD: the same tuned holds with the fold REMOVED (f = 0) score worse than 0.0020 (holds tuned for the fold don't transfer) | must make noise |

## Rec 2 · the sideways push, in a 2×2 model
Two levels (S, T0): H = [[−J(ε), ΔB/2], [ΔB/2, 0]], J(ε) from the same formula, the same pulses and gradient turns.
Interaction-picture error of one exchange pulse: E = U₀† U, where U₀ is the same pulse with ΔB = 0 during it. Write
E = exp(−i a·σ/2) and read a = (a_x, a_y, a_z).
Fold geometry: a trim of b before and after a pulse of exchange phase Φ acts in the pulse's own frame along x̂ AND along
x̂ rotated by Φ. So one b reaches an error only through x̂ + n_Φ. The prediction is a least-squares b over the three
pulses, with f = 2b/ΔB.

| id | call | scored by |
|----|------|-----------|
| M0 | Instrument: the 2×2 sequence reproduces five-level P(δ=0) at f = 0 (0.9944) and at f = 28.75 (0.9993), each within 0.002 | 2×2 vs record |
| M1 | For all three pulses, the transverse part √(a_y² + a_z²) exceeds |a_x|: the push is mostly sideways | 2×2 |
| M2 | The x-only prediction (b = mean a_x, ignoring the geometry) gives f < 14: x alone misses by more than 2× | 2×2 |
| M3 | The geometric least-squares prediction lands within ±20% of 28.75 | 2×2 vs five-level |
| M4 | The 2×2 full-sequence scan peaks within ±5% of 28.75 | 2×2 vs five-level |
| M5 | KNOWN-BAD: with ΔB switched off during the exchange pulses (no push), the 2×2 scan optimum misses 28.75 by more than 20 | must make noise |

## Rec 3 · Lean: the reflection for any vector
Homogeneous form, with no unit condition needed: for u = (c, s) and n_3φ written as (c³ − 3cs², 3c²s − s³),
2(u·w)u − |u|²w = |u|⁴·(c, −s), for EVERY integer c, s. Proof: expand, normalize the monomials (ac_nf), then omega.
No `ring`, and no `grind` (grind proves it but pulls in Classical.choice, which the gate forbids).

| id | call | scored by |
|----|------|-----------|
| L32 | De Moivre step: (c² − s², 2cs)·(c, s) as complex numbers = (c³ − 3cs², 3c²s − s³) | ac_nf + omega |
| L33 | The reflection identity, x and y, for all c, s | ac_nf + omega |
| L34 | Corollary: if c² + s² = 1, the reflection is exactly (c, −s) = n_−φ | rewrite |
| L35 | KNOWN-BAD: the reflection lands on +s, and reflecting n_2φ also gives n_−φ. Both FALSE | exactly 2 errors |
| L36 | Every new theorem rests on propext / Quot.sound only | gate 3b |

## Second round (written after M0–M5 ran, before these ran)
First round: M1 LIT, M2 LIT (x-only 2.2), M3 DEAD (geometry 6.5), M4 DEAD (2×2 peak 25.4, 12% off). **M5, the known-bad,
was SILENT:** with no push during the pulses, the 2×2 still wants f = 19. The fold is NOT mostly about the push.
Re-examined: the hum J_off = 0.0005 stays on through each gradient turn (π/ΔB ≈ 314), which is ≈ 0.16 rad of z-turn per
π-turn. Trimming the turns trims that too. Already measured, so recorded, not called: push off and hum on gives f = 19.0.

| id | call | scored by |
|----|------|-----------|
| M5b | KNOWN-BAD, replacing M5: push AND hum both off; the 2×2 optimum must miss 25.4 by more than 20 (expected ≈ 0) | must make noise |
| M6 | Push on, hum off: the optimum lies within ±30% of the geometric prediction 6.5 (the geometry does predict the push's share) | 2×2 |
| M7 | Shares add: f(hum only) + f(push only) is within 15% of f(both) = 25.4 | 2×2 |
| M8 | The hum's share is the larger: f(hum only) > f(push only) | 2×2 |

## Scores (appended after the runs)
| id | score | measured |
|----|-------|----------|
| T4 | LIT | fold + averaged tune: total averaged failure **0.00110** (untuned 0.00734, fold 0.00253, tune 0.00219): −85%. 103 evals, converged |
| T5 | DEAD | P(δ=0) 0.99913 < 0.9995, BUT recovery 99.5%. The averaged objective traded zero-field fidelity for robustness: the opposite trade from v0+8's one-point tuner |
| T6 | PASS | same holds with the fold removed: 0.00553, made noise |
| M0 | PASS | 2×2 reproduces five-level: 0.9953 vs 0.9944, 0.99943 vs 0.99930 |
| M1 | LIT | transverse > |a_x| for all three pulses (0.037/0.028, 0.022/0.006, 0.039/0.010) |
| M2 | LIT | x-only prediction 2.17 |
| M3 | DEAD | geometric prediction 6.50 vs the five-level 28.75, but see M6: it predicts the PUSH's share exactly |
| M4 | DEAD | 2×2 peak 25.42 vs 28.75 (12% off; the S(0,2) admixture is missing from the 2×2) |
| M5 | DEAD (silent known-bad) | push off still wants 19.13: the hum carries most of the fold. Replaced by M5b |
| M5b | PASS | push and hum off: f = 0.00, P = 1.000000 |
| M6 | LIT | push only: 6.50 = geometric prediction 6.50 |
| M7 | LIT | hum 19.13 + push 6.50 = 25.63 vs both 25.42 |
| M8 | LIT | the hum is the larger share (3/4) |
| L32–L34 | LIT | de_moivre, reflect_x, reflect_y (all integers), reflect_unit; propext / Quot.sound only |
| L35 | PASS | KnownBad11: lands on +s ✗ (gives (4, −4)), n_2φ ✗ (gives (1, 0)) |
**Re-examined:** v0+9's cause for the 6× (the sideways push) was mostly wrong: about 3/4 of the fold compensates the hum
during the gradient turns. Tombstone 018 corrects tombstone 016's cause line.
