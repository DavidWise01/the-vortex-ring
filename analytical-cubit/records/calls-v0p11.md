# Calls · analytical cubit · v0+11 · 2026-12-15 (appended; v0 to v0+10 untouched)

## Rec 1 · project the five-level model onto two states
At each ε, the lower singlet is |S̃⟩ = α|S(1,1)⟩ + β|S(0,2)⟩ (the lower eigenvector of [[0, √2t], [√2t, −ε]]). Projected
2×2 in {S̃, T0}: energy −J(ε) (as before) and push coupling **α(ε)·ΔB/2** (the plain 2×2 used ΔB/2). At the exchange
hold, ε = 0 and α = 1/√2: the push is 71% as strong as the plain 2×2 assumed. Basis-rotation (non-adiabatic) terms are
left out.

| id | call | scored by |
|----|------|-----------|
| P0 | Instrument: the projected 2×2 at f = 0 matches five-level P(δ=0) 0.99438 closer than the plain 2×2 did (0.99529, off by 9.1e-4) | 2×2 vs record |
| P1 | The projected 2×2 peak lies within ±5% of 28.75 (the v0+10 M4 call, retried) | 2×2 vs five-level |
| P2 | Four-way switch-off in the projected model: hum + push = both, within 5% | projected 2×2 |
| P3 | The push share SHRINKS from 6.50 (coupling × 0.71 during the pulse) while the hum share stays 19.13 ± 0.5 (the hum lives in the gradient turns, where α ≈ 1) | projected 2×2 |
| P4 | KNOWN-BAD: forcing α = 1 everywhere must reproduce the plain 2×2 peak 25.42 ± 0.05, which misses 28.75 by more than 2 | must make noise |

## Rec 2 · turn down the hum at its source
Gradient turns (and the ramps' far end) at a more negative ε_off. J_off: −2000 → 0.00100, −4000 → 0.00050,
−8000 → 0.00025. Holds re-solved for each ε_off (the ramp area changes). Five-level fold scan 0..70 (step 2), then refine.

| id | call | scored by |
|----|------|-----------|
| H0 | Instrument: the new code path at ε_off = −4000 reproduces the v0+9 peak 28.75 ± 0.1 | five-level |
| H1 | ε_off = −8000 (J_off halved): the fold drops by 9.5 ± 2.5 (to 16.75–21.75) | five-level |
| H2 | At −8000 the peak P(δ=0) is ≥ 0.9993 (no worse than −4000) | five-level |
| H3 | At −8000 the leak into (0,2) after BB1 is ≤ 1e-3 (a twice-longer ε swing in the same ramp time) | five-level |
| H4 | KNOWN-BAD: ε_off = −2000 (J_off doubled): the fold must RISE above 33.75 | must make noise |

## Rec 3 · Lean: first-order errors add
Toggling-frame first-order error: err(vs) = Σ_k R_k·v_k, with R_k integer 3×3 matrices (the frames) and v_k the
perturbation vectors of each step. Linear in the v_k, so push + hum = both, at first order.

| id | call | scored by |
|----|------|-----------|
| L37 | mv is additive: R·(a + b) = R·a + R·b, for every integer matrix and vector | omega |
| L38 | err is additive over the whole sequence, for EVERY length and every frame list (induction) | induction |
| L39 | A concrete BB1-like frame list: err(push) + err(hum) = err(push + hum) | decide |
| L40 | KNOWN-BAD: the second-order (cross-product) term is additive too; and the first-order error ignores step order. Both FALSE | exactly 2 errors |

## Scores (appended after the runs)
| id | score | measured |
|----|-------|----------|
| P0 | DEAD | projected 2×2 at f = 0: 0.99537, off by 9.9e-4, no closer than the plain 2×2 (9.1e-4) |
| P1 | DEAD | projected peak 25.31 vs 28.75: projection moved the peak by −0.11, the wrong way |
| P2 | LIT | shares still add: hum 19.13 + push 6.39 = 25.52 vs both 25.31; none 0.00 |
| P3 | LIT | push share shrinks only 6.50 → 6.39: the push acts mostly on the ramps, where α ≈ 1, not at the ε = 0 hold |
| P4 | PASS | α = 1 reproduces 25.42 and misses 28.75 by 3.34 |
| H0 | PASS | new code path at −4000: 28.752 = v0+9 |
| H1 | LIT | ε_off −8000: fold 17.67, drop **11.08** (called 9.5 ± 2.5) |
| H2 | LIT | peak P at −8000 0.99959, better than −4000's 0.99930 |
| H3 | LIT | leak at −8000 1.1e-4 |
| H4 | PASS | ε_off −2000: fold 46.77, made noise |
| L37–L39 | LIT | mv_add, err_add (every length, induction), shares_add (decide); propext / Quot.sound only |
| L40 | PASS | KnownBad12: second order additive ✗, order-free ✗ |

**Re-examined (the house rule after P0/P1 died), recorded and not called:** the 2×2 model at all three ε_off.
| ε_off | 2×2 both | 2×2 push | 2×2 hum | five-level | gap | gap / J_off |
|-------|----------|----------|---------|------------|-----|-------------|
| −2000 | 42.50 | 6.39 | 36.88 | 46.77 | 4.27 | 4267 |
| −4000 | 25.31 | 6.39 | 19.13 | 28.75 | 3.44 | 6886 |
| −8000 | 15.99 | 6.39 | 9.65 | 17.67 | 1.69 | 6753 |
The push share is flat at 6.39 and the hum share is proportional to J_off (19.13 → 9.65 when halved). **The missing 12% scales with
J_off too** (gap/J_off ≈ 6800 at −4000 and −8000): it is part of the hum's share that the 2×2 leaves out, NOT the S(0,2)
admixture. Its mechanism is unidentified: AMBER. The H1 drop of 11.08 = the 2×2 hum share halving (9.48) + the gap halving (1.75).
