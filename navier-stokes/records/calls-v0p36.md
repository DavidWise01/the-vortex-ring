# Calls v0+36 (2026-12-15) — width-aware WENO5 in the solver, the extra step-up, WENO-Z weights in Lean
Written BEFORE any run. "Width-aware" = every candidate's coefficients solved from the actual cell edges so it is exact for
quadratics (W1 generalised to all three candidates), and linear weights solved so the blend is exact for quartics.
Smoothness indicators stay the uniform formulas.

| id | call | scored | stamp |
|----|------|--------|-------|
| N1 | on the focused grid every width-aware candidate AND the full nonlinear WENO5 reproduce a quadratic's face values to < 1e-12 relative (r, z, cells and dual cells) | candidates 4.7e-14, full WENO5 1.5e-14 at 356 faces (gate 39) | LIT |
| N2 | the uniform-weight WENO5 misses the same quadratic by > 1e-4 on the focused grid (known-bad) | 2.7e-3 | LIT |
| N3 | the width-aware linear weights are positive at every face of the focused and gentle grids | min 0.029 focused, 0.052 gentle | LIT |
| N4 | gentle N = 96, full WENO5: width-aware weights cut the 91 energy step-ups to under 10 | 120 step-ups with width-aware weights vs 98 with equal-spacing (both multigrid; v0+33 with SOR: 91). Worse, not better | DEAD |
| N5 | gentle N = 96, full WENO5: energy at 0.82 stays ≥ 0.91 with width-aware weights (uniform weights: 0.9130) | 0.9112 (equal-spacing 0.9130) | LIT |
| S1 | uniform N = 96, Γ WENO5 · η MC: the 4th step-up goes away if the first 4 steps use MC | under SOR yes: 4 → 3. But with multigrid there are NO early step-ups at all, MC or Γ WENO5: they were the SOR's | LIT |
| S2 | it also goes away with the first steps' dt cut 4× (0.004 → 0.001 while t < 0.02) | no: 5 step-ups under SOR (smaller steps, more under-solved starts) | DEAD |
| S3 | MC's own 3 early step-ups also go away with the 4× smaller first steps | no: 4 under SOR. With multigrid: 0 | DEAD |
| Z1 | Lean: WENO-Z weights (cleared denominators) are each ≥ 0, each ≤ their sum, and the sum is > 0, for ANY β ≥ 0, τ, ε > 0, d > 0 | WenoZ.weights_ok (core Lean, denominators cleared, any β ≥ 0, τ, ε > 0, d > 0) | LIT |
| Z2 | Lean: when τ = 0 (smooth data) the WENO-Z weights equal the linear weights exactly | WenoZ.smooth_is_linear: τ = 0 ⇒ A_k = d_k · P, one common P | LIT |

## Scored (after the runs)
N1 N2 N3 N5 S1 Z1 Z2 LIT · N4 S2 S3 DEAD  →  7 LIT, 3 DEAD.
- The "single extra step-up" of v0+35 was the fixed-sweep SOR, not WENO5: with multigrid, uniform N = 96 has 0 step-ups for MC
  AND for Γ WENO5 · η MC. The stop rule therefore passes on the uniform grid, and on the gentle grid (0). On the focused grid
  Γ WENO5 · η MC has 16 step-ups of ~1.7e-8 (MC: 0), so it fails there.
- Decision: the lab's face rebuild now follows the grid until you pick one: Γ WENO5 · η MC on uniform and gentle, MC on focused.
- [nobody asked] width-aware weights make the stretched grids WORSE for energy, though exact: Γ WENO5 · η MC gentle 0 → 81
  step-ups, focused 16 → 150; full WENO5 gentle 98 → 120. They ship as an option ("Width-aware"), not the default. Being right
  for quadratics is not the same as being dissipative; the smoothness indicators are still the equal-spacing formulas.
