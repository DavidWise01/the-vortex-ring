# Calls for v0+8 (2026-12-10), written before any code
## 1. One more uniform grid (192², frictionless, matched scheme, to t = 0.6)
- G1 the step from 128² to 192² at t = 0.5 is BIGGER than the step from 96² to 128² (16.5). ~55%
## 2. Measure the sharpening directly
Width w = sqrt(area where |η| ≥ half its peak, in the peak's lobe); steepest slope s = max |∇η|.
- W1 inside the window where the grids agree (t ≤ 0.3) the width shrinks and the slope grows on every grid. ~80%
- W2 that window is too short to tell a power law (w ~ (T−t)^β) from an exponential squeeze; I will NOT fit
  T unless the grids agree on w over a wider window. ~75%
## 3. Grids that crowd in (static: crowd cells where the peak travels — r 0.55-0.85, z ≈ 1/3 and 2/3)
Derivation first: map r = R(ξ), z = Z(ζ) with ξ, ζ uniform. Fluxes are differences of ψ (no metric needed);
J_phys = J_ξζ/(R′Z′); the flow solve comes from the energy Σ w_f (Δψ)² with face weights Z′/(rR′) and
R′/(rZ′), so it stays symmetric and stays separable (one generalised eigenproblem up the height, then
one tridiagonal per mode). Area weights R′Z′h² go into every total. The mirror push becomes K/(2 r R′Z′ h²).
- M1 with the identity map the crowded code reproduces the uniform code to roundoff. ~85%
- M2 on a crowded grid the total swirl is exact and energy has only time error. ~75%
- M3 known-bad: dropping the Z′ factor from the radial face weight breaks the energy (from space). ~80%
- M4 crowded 128 (≈ 2.4× finer near the peak) lands between uniform 192 and uniform 300 at t = 0.5, i.e. it
  extends the agreement window past t ≈ 0.3 a little but not to t = 0.6. ~45%

## SCORED after the runs (appended; calls above untouched). Raw logs: records/sharpening_v0p8/
- G1 HIT: t = 0.5, uniform 128 → 192 step = 26.8, bigger than 96 → 128 (16.5). The uniform approach cannot settle it
- W1 HIT on width, PARTIAL on slope: inside t ≤ 0.3 the width shrinks on every grid (0.153 → 0.127). The steepest
  slope does NOT converge even at t = 0.3 (1686 / 2055 / 2039 / 2289) — gradients need more cells than heights
- W2 HIT: the agreement window is t ≤ ~0.33; no power law fitted. On the FINEST grid only (AMBER, not converged):
  the width's shrinking SLOWS after t = 0.45 (0.0556 → 0.0473 → 0.0451 → 0.0420) while the peak grows by a near-
  steady ×1.26-1.33 per 0.05 — on that grid, exponential-looking, not accelerating. Finer grids raise both rates
- M1 HIT: identity map reproduces the uniform code to 8.2e-16
- M2 HIT (second draft): crowded solve = dense to 9.8e-15; total exact; energy drift ×19.6 per dt halving.
  FIRST DRAFT WRONG: transforming back with an extra diag(Z′) — the solve missed by 3.9e-1, caught by the dense check
- M3 HIT (second draft): Z′ dropped from the push only → energy 0.932845 at both dt. My first known-bad (drop Z′
  everywhere) was ill-chosen: a consistently wrong symmetric operator keeps its own energy, so it would not fail
- M4 HIT: crowded 128 (150.9 at t = 0.5) beats uniform 192 (138.1); worth ≈ 2× near the peak; the agreement window
  grows from t ≈ 0.3 to ≈ 0.33, not to 0.6
- NEW TOOL: slope × smallest cell ÷ peak = a resolution meter. 0.08-0.21 at t = 0.3 (resolved); 0.4-1.0 by t = 0.5-0.6
  on every grid (the peak changes by its own size across one cell: not resolved)
