# Calls v0+28 (2026-12-14) — energy-conserving carrying of the rolling, three-stage step
Written BEFORE any run. Baselines (v0+27, corner layout, MC flux carrying, RK2, N = 96 uniform unless said):
early rise (max E/E0 − 1, t ≤ 0.3) can 3.2e-3, smoke 1.8e-3; focused can 5.3e-3; energy at t = 0.82: uniform 0.9085, focused 0.9122.

Design, worked out on paper before coding:
- The meridional carrying, ∂t(rη) + ∂r(r u_r η) + ∂z(r u_z η), is exactly the Jacobian J(ψ, η) = ψ_r η_z − ψ_z η_r.
  On the tensor (stretched) grid, J_phys = J_index / (corner area), so Arakawa's index-space Jacobian keeps
  Σ ψ·J = 0 (zero energy made by carrying) on the focused grid as well as the uniform one.
- Smoothing in the form ρ_t = κ·Lρ with ρ = r²η, where L is the SAME operator the stream function is solved with. Then
  the change in the energy is −2κ⟨ρ, ρ⟩ ≤ 0 exactly (L is symmetric). Bonus found on paper: L(r²η) = r²(η_rr + 3η_r/r + η_zz),
  which is exactly the physical viscous term for η. So "smoothing" IS viscosity, written so it can only remove energy.
- RK2 on a pure carrying (skew) operator AMPLIFIES: |R(iy)|² = 1 + y⁴/4. SSP-RK3 damps slightly: 1 − y⁴/12 + y⁶/36 ≤ 1 for y² ≤ 3.
  So the time-step half of the rise should flip sign.

| id | call | scored | stamp |
|----|------|--------|-------|
| A1 | Σ ψ·J = 0 to 1e-12 on random fields, both grids | 8e-18 uniform, 2e-18 focused | LIT |
| A2 | smoke ring, Arakawa + RK3 + κ: energy never rises | uniform: 0 steps up. Focused: first run showed a 1.05% RISE. It was the START: 600 relaxation sweeps don't converge ψ on the stretched grid, so E0 itself was read low. With a converged start (6000 sweeps) the rise was 1e-5 at 60 sweeps a stage and 0 at 200 | LIT after the start-up fix |
| A3 | can, same scheme: never rises | uniform 0 steps up; focused 0 steps up | LIT |
| A4 | κ = 0 smoke loses < 0.5% by 0.82 | loses nothing (1.0000) — but the can at κ = 0 fills with grid noise (noise index 9.5e-2 vs MC 7.8e-3, peak 90 vs 56) | LIT (with the cost stated) |
| A5 | clean-field κ gives ≥ 0.92 at 0.82 | κ 1e-4: 0.899 (still noisy 3.8e-2); κ 3e-4: 0.877 (noise 1.2e-2); κ 1e-3: 0.822. A clean field costs MORE energy than the limiter does | DEAD |
| A6 | RK3 halves the flux scheme's rise | can: 3.2e-3 → 0 (uniform), 0 (focused); smoke: one step up of 1.1e-4 | LIT |
| A7 | Σ rΓ drift < 1e-12; gates 29–31 pass | ~2e-14 over 0.82; all pass | LIT |

## Verdict
- The early rise is gone in both schemes once the step is three-stage. Half of it was the 2-stage step (RK2 grows a carrying
  mode: |R|² = 1 + y⁴/4). The rest was how the rolling was carried (flux + limiter on an RK2 step).
- Part of what v0+26/27 called "the early rise on the focused grid" was the START: an unconverged ψ made the starting energy
  read low. The start now gets 4000 sweeps.
- Arakawa makes no energy by construction (Lean R1, gate 32), but on its own it makes grid noise. The smoothing needed to
  clean that noise up costs more energy than the limited flux scheme loses. Measured best: limited flux + RK3 (0.896 at 0.82,
  uniform, clean). The lab defaults to that and offers Arakawa + κ as the provable option.
Score: A1 A3 A4 A6 A7 LIT · A2 LIT after a fix · A5 DEAD. Caught by a control: 0. Caught by a person (me, reading a 1% jump
that the proof said could not happen): 1, the start-up ψ.
