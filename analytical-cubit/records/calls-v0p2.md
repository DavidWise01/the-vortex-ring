# Calls · analytical cubit · v0+2 · 2026-12-15 (appended; v0, v0+1 untouched)

Setup as B4d: t = 1, ε_off = −4000, ΔB = 0.01, arctan ramps κ = 0.02, J_on = √2.

## Rec 2 · the offset, derived without fitting
Claim: the +0.146 rad is NOT from the ramps. It comes from the two half-swaps at ε_off, where the hum is not quite
off: J_off = 0.0005 acts for 2 × π/(2ΔB) = 314 time units, which tilts each half-swap's axis by J_off/ΔB = 0.05 rad.

Formula F (no fitted number): P = |⟨T0| U_half · Rz(Φ) · U_half |S⟩|², where
- U_half = the exact 2×2 rotation at ε_off with BOTH ΔB and J_off, for time π/(2ΔB);
- Φ = ∫ J(ε(s)) ds over ramps + hold (the full J, nothing subtracted);
- the ramps are sudden for ΔB: they cross the J ≈ ΔB band in ~0.1 time units.

| id | call | scored by |
|----|------|-----------|
| D1 | F matches the 9 recorded five-level B4d rows with NO fit | max \|ΔP\| < 0.01 |
| D2 | The offset implied by F lies in [0.10, 0.20] rad (fitted value: 0.146) | fit cos² to F's own curve, compare |
| D3 | Known-bad: drop J_off from the half-swaps and F misses the rows again | max \|ΔP\| > 0.05 (must make noise) |

## Rec 1 · noise on the tilt
Quasi-static tilt noise: ε(s) → ε(s) + δ, δ ~ N(0, σ²), the same δ for the whole pulse.
Phase sensitivity S = ∂Φ/∂δ = ∫ J′(ε(s)) ds, with J′ = ½ + ε/(4√(ε²/4 + 2t²)).
Hand estimate for one arctan ramp: (π/2 − 1)/(2κ√8·t) = 5.05, so both ramps ≈ 10.1. The hold adds ½τ.

| id | call | scored by |
|----|------|-----------|
| N1 | Ramp sensitivity, both ramps, = 10.1 ± 0.3 (analytic, above) | numeric integral |
| N2 | The ramps carry MORE sensitivity than the swap hold (τ ≈ 2.2 adds ≈ 1.1) | ratio > 5 |
| N3 | Visibility V(σ) = exp(−σ²S²/2) matches the Gauss–Hermite average of F within 0.02, σ ∈ {0.02, 0.05, 0.1, 0.2} | 24-node average |
| N4 | At σ = 0.1 the swap-or-return contrast falls to 0.55 ± 0.05 | from N3 |
| N5 | Full five-level check at σ = 0.05: the averaged swap P matches F's average within 0.02 | 12 five-level runs |
| N6 | Trade-off: S ∝ 1/κ exactly, while leakage rises with κ (κ = 0.02, 0.05, 0.1) | analytic S; five-level leak |
| N7 | KNOWN-BAD: tunnelling off (t = 0): tilt noise smears nothing, V = 1 for every σ | must hold to 1e-12 (makes noise by staying silent where the live one does not) |

## Rec 3 · Lean
| id | call | scored by |
|----|------|-----------|
| L7 | The whole switch (tunnelling t and tilt e, all integers) sends T+, T0, T− to zero | simp, all t, e |
| L8 | It sends the singleton to 2t·(0,2): the switch reaches the singleton and only the singleton | simp |
| L9 | Known-bad: "the switch kills the singleton (t = 1)" and "same-sign tunnelling kills T0" are rejected | exactly 2 errors |

## Scores (after the runs, appended)

| id | score | measured |
|----|-------|----------|
| D1 | LIT | F with no fit vs the 9 recorded five-level rows: max 8.9e-3 (< 0.01) |
| D2 | LIT | F implies an offset of +0.129 rad, inside [0.10, 0.20]; the fit gave +0.146. Its raw size: J_off × half-swap time = 0.157 |
| D3 | LIT (made noise) | drop J_off from the half-swaps: misses by 0.058 |
| N1 | LIT | both ramps 10.0903 = the closed form (π/2 − 1)/(κ√8·t) |
| N2 | LIT | swap hold adds 1.111; the ramps carry 9.1× more noise sensitivity than the hold that does the work |
| N3 | **DEAD** | max 0.031 > 0.02: the Gaussian law ignores J's curvature in tilt and under-reads the visibility (σ 0.1: 0.563 vs 0.534; σ 0.2: 0.112 vs 0.081) |
| N4 | LIT | contrast at σ = 0.1: 0.563 |
| N5 | LIT | five-level noisy average 0.9152 vs F 0.9186 |
| N6 | LIT | S·κ = 0.2018 at κ = 0.02, 0.05, 0.1; leak 2.0e-4 → 1.2e-3 → 4.8e-3 |
| N7 | LIT (after an instrument fix) | with t = 0, the visibility is identical at both σ. The first run carried the t > 0 formula to t = 0 (graveyard/005) |
| L7–L9 | see the Lean section | |

Tally (simulator calls): 9 LIT, 1 DEAD. Controls caught 1 instrument bug (N7).

## Lean scores (appended)
| L7 | LIT | `switch_kills_r`, `switch_kills_g`, `switch_kills_b`: every integer t, e |
| L8 | LIT | `switch_reaches_singleton`: the result is 2t·(0,2) |
| L9 | LIT | KnownBad3: 2 errors, both by decide |
Gate control caught: the first proof ran omega on a five-way ∧ and pulled in Classical.choice (8 theorems flagged by
check 3b). Split into five goals first; now 0 outside the basics.
