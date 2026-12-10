# Calls for v0+7 (2026-12-10), written before any code
## Derivation (first principles, done before the calls)
E = Σ Γ²/r + Σ ψ η r. Write the flow solve in conservative form, r ∂r((1/r) ∂r ψ) + ψ_zz = −r² η, i.e. L = r·A with
A symmetric. Then E_pol = −Σ ψ A ψ and dE_pol/dt = 2 Σ ψ r η_t. The carrying of η gives −2 Σ ψ J(ψ, η) = 0.
Carry Γ in flux form (any form linear in ψ). Then dE_swirl/dt = −Σ ψ·K(Γ) for one fixed K (the "mirror" of the
carrying with respect to ψ). Choose the push S = K(Γ)/(2r): dE_pol/dt gets +Σ ψ·K. Total: exactly 0.
## 1. Fast solve
- Q1 sine transform in height + one tridiagonal solve per height-mode reproduces the dense solve to < 1e-10;
  known-bad: the continuous eigenvalues (πk)² instead of the grid's own miss by > 1e-3. ~90%
## 2. The matched pair
- Q2 flux-form Γ with wall fluxes 0: total swirl Σ rΓ kept to roundoff (< 1e-12), independent of dt. ~85%
- Q3 with the matched push S = K/(2r), energy drift shrinks ~16× when dt halves (RK4): only time error left. ~60%
- Q4 the matched push is a CONSISTENT approximation of ∂z(Γ²)/r⁴: its difference from the centred push falls
  ~4× per grid halving away from the axis. If not, the pair is matched but wrong physics. ~55%
- Q5 known-bad: the centred push in the same scheme drifts energy by an amount that does NOT shrink with dt. ~85%
## 3. Finer grids and the wall (frictionless, matched scheme, t to 1)
- Q6 with exact energy the grids still disagree past some time — the sharpening outruns them. ~60%
- Q7 the ring-spin peak moves toward the OUTER wall as it sharpens. ~50%

## SCORED after the runs (appended; calls above untouched)
- Q1 HIT: fast solve matches dense to 7.1e-15; continuous-eigenvalue known-bad misses by 3.4e-2; (1/r)·L
  symmetric to 1.8e-12
- Q2 HIT: total swirl 1.00000000000000 at every dt (flux form, wall and axis faces carry nothing)
- Q3 HIT, better than called: energy drift 4.5e-6 → 1.3e-7 → 3.3e-9 as dt halves (ratios 35, 40; the mirror is
  exact to 3.5e-16, so all that is left is time-stepping error)
- Q4 HIT: matched push vs exact ∂z(Γ²)/r⁴ (r ≥ 0.2): 7.95e-2 → 2.07e-2 → 5.22e-3, ratios 3.85, 3.96 —
  second order. The pair is matched AND right
- Q5 HIT: centred push in the same scheme: energy +2.0209% at dt 0.004 and at dt 0.002 — from space
- Q6 HIT: even with exact energy and total, the grids agree only to t ≈ 0.3. Peak at t = 0.5: 55.6 / 66.8 /
  78.5 / 94.8 / 111.3 on 32² / 48² / 64² / 96² / 128²; the step between grids is GROWING. Not settled
- Q7 PARTIAL: the peak moves outward (r 0.48 → ~0.78 by t = 1) toward the outer wall, but stays ~0.2 away
  by t = 1; it alternates between two mirror lobes (z ≈ 0.35 and 0.65, exact up/down symmetry)
