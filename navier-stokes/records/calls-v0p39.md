# Calls v0+39 (2026-12-15) — Arakawa + limited correction for η, full WENO5 retested, the two flux forms in Lean
Written BEFORE any run. "arakawa+" = M_t from Arakawa's energy-exact Jacobian PLUS, at every dual face, F·(ef − centred) with ef the
limited (MC or WENO5) face value and centred = ½(η_a + η_b). The correction's energy rate is exactly the loss map's rolling part.

FLAG (on the recommendation, before running): "so the correction can only damp" is not guaranteed face by face. Each face adds
2·F·(ef − centred)·(ψ_b − ψ_a) to dE/dt, and nothing forces that sign at every face; the loss map's rolling total has been negative
in every run so far, which is a measured fact, not a theorem. The gate measures it; the claim below is about totals.

| id | call | scored | stamp |
|----|------|--------|-------|
| A1 | focused N = 96, t 0.1–0.3: energy budget leftover (ΔE − ∫ loss map) with arakawa+ is ≤ 1e-5 (flux form: 2.1e-4) | −2.0e-6 (MC) and −5.6e-7 (WENO5) vs flux-form +2.1e-4; whole run −1.7e-5 vs +1.6e-3 (gate 42 at N = 48: 1.2e-6) | LIT |
| A2 | full WENO5 + width weights only + arakawa+, κ_s = 0: 0 step-ups on uniform, gentle AND focused N = 96 | 0 · 0 · 0 | LIT |
| A3 | …with energy at 0.82 above the Γ-only default on each grid (uniform 0.9036, gentle 0.9088, focused 0.9083) | uniform 0.9047 > 0.9036 yes; gentle 0.9024 < 0.9088, focused 0.8993 < 0.9083 no. But the flux-form numbers it is measured against carry their own hidden gain (+1.6e-3 over the run on the focused grid, ~0.6% of E) | DEAD |
| A4 | …and peak |η| at 0.82 within 5% of full WENO5 with flux carrying (sharpness kept) | not within 5% — SHARPER: uniform 86 vs 83 (+4%), gentle 217 vs 178 (+21%), focused 257 vs 216 (+19%) | DEAD |
| A5 | the rolling loss-map total under arakawa+ is ≤ 0 at every step to 0.82 (the measured, not proven, "only damps") | rolling map > 0 at 0 of ~1250 steps, every grid | LIT |
| A6 | uniform N = 96: arakawa+ with MC on η equals neither flux-MC nor plain Arakawa (it is a third scheme): E differs from both by > 1e-4 | arakawa+ 0.8959 vs flux 0.8956 (2.3e-4) and plain Arakawa 0.9128 (1.7e-2) | LIT |
| K1 | Lean: on a 1D mesh of ANY widths, the skew-symmetric (Arakawa-type) carrying conserves Σ h_i u_i² exactly, for any velocities | FluxForms.plain_neutral — the widths cancel; skew form neutral on any widths | LIT |
| K2 | Lean: the centred flux form does NOT conserve it on a stretched mesh: an explicit 3-cell counterexample with a nonzero rate | false as written: in Σhu² with a divergence-free flux there is NO counterexample (K1). The leak is in the solver's ψ·η energy: weighted_stretched_leaks (widths 1, 1, 2 → −3) | DEAD |
| K3 | Lean: the same centred flux form DOES conserve it when the widths are equal and the velocity uniform (so the leak needs stretching or a varying velocity) | weighted_uniform (any symmetric circulant weight, any values) + weighted_equal_check | LIT |

## Scored (after the runs)
A1 A2 A5 A6 K1 K3 LIT · A3 A4 K2 DEAD  →  6 LIT, 3 DEAD.
- arakawa+ closes the energy budget (leftover ~1e-6, from 2e-4) and removes every step-up with full WENO5 on all three grids, with
  κ_s = 0: the stretch-confined damping is no longer needed and is left at 0 (slider kept).
- Its energy at 0.82 is LOWER than the flux-form runs on stretched grids — because the flux form's energy was partly made by the
  carrying itself (+1.6e-3 over the focused run). Compared like with like (budget-closed schemes), arakawa+ WENO5 is the first one
  with no hidden gain and no step-ups; its peaks are 19–21% sharper.
- New lab default: full WENO5, η as Arakawa + limited correction, width weights only. The κ_s slider stays at 0.
- The 1D Lean flag: the requested counterexample does not exist in the plain energy; it exists in the energy the solver uses.
