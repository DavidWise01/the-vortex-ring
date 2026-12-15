# Calls v0+40 (2026-12-15) — each side's energy books, the convergence study redone honestly, Arakawa's skew in Lean
Written before any result was read (the convergence runs were launched a moment earlier, in the background; no output had been
opened). Honest scheme = full WENO5, η by Arakawa + limited correction, width weights only, multigrid tol 1e-6.

Split books. E = E_s + E_r, E_s = Σ Γ²/r·(cell area), E_r = Σ ψ·M·(corner area). The exact-exchange push moves energy between them
at rate X = −Σ ψ·D (into the rolling); the centred swirl transport is its mirror (−X). So
  swirl leftover   = ΔE_s − ∫(swirl map − X) dt,   rolling leftover = ΔE_r − ∫(rolling map + X) dt.

| id | call | scored | stamp |
|----|------|--------|-------|
| S1 | the two leftovers add up to the v0+39 single leftover (to < 1e-7 on the same runs) | by construction: X enters the two sides with opposite signs, so they sum to ΔE − ∫ map exactly (round-off) | LIT |
| S2 | arakawa+, N = 96, whole run to 0.82, all three grids: |swirl leftover| < 1e-5 AND |rolling leftover| < 1e-5 | gentle (−9.3e-6 / +8.5e-6) and focused (−7.5e-6 / +7.2e-6) yes; uniform swirl −1.29e-5 no — at the default step | DEAD |
| S3 | of the −2e-5 whole-run total, most (> half) sits on the SWIRL side (the rolling is Arakawa-exact) | no side holds it: with trapezoid sums the whole-run total is −4.4e-6 / −7.2e-7 / −3.5e-7; v0+39's −2e-5 was the one-ended sum. The sides' ±7–13e-6 mirror each other and shrink ~4× per halved step: time error in the large exchange (∫X ≈ 0.18) | DEAD |
| S4 | flux form, focused: the rolling leftover carries the gain (> 1e-3 over the run), the swirl leftover stays < 1e-5 | rolling +1.74e-3, swirl −7.5e-6 | LIT |
| C1 | energy at 0.82 converges monotonically 48 → 96 → 192 on each grid (differences shrink by ≥ 2× per halving) | ratios 1.32 / 1.12 / 1.19 (uniform / gentle / focused), not ≥ 2 | DEAD |
| C2 | the three grids agree more closely at N = 192 than at 96 (spread of E(0.82) shrinks) | spread 0.0064 → 0.0054 → 0.0061: no | DEAD |
| C3 | observed order of E(0.82) between 1 and 3 on each grid | p ≈ 0.4 / 0.17 / 0.25 at 0.82 (at t = 0.5: 1.06 / 1.30 / 1.36) | DEAD |
| C4 | peak |η| at 0.5 keeps rising with N on every grid (the sheet is not resolved at 192, as in the flux-form study) | uniform 68 → 93 → 141, gentle 100 → 155 → 206, focused 112 → 172 → 215 | LIT |
| C5 | 0 energy step-ups in all nine runs | 0 in all nine | LIT |
| J1 | Lean: Arakawa's 9-point Jacobian average is skew — Σ ψ·J(ψ, η) = 0 and Σ η·J(ψ, η) = 0 — on a 3×3 interior with any values (index form) | ArakawaSkew.psi_skew, eta_skew (5×5 corner grid, any values) | LIT |
| J2 | Lean: dividing by the corner area and re-weighting by it cancels, so the skew holds in the solver's area-weighted product on ANY tensor grid | ArakawaSkew.cancel + area_weighted_skew (any corner areas) | LIT |

## Scored (after the runs)
S1 S4 C4 C5 J1 J2 LIT · S2 S3 C1 C2 C3 DEAD  →  6 LIT, 5 DEAD.
- Both sides' books close to time-integration error: each side's leftover falls ~4× when the step is halved (2.6e-7 → 7.2e-8 at
  N = 96 focused to t = 0.3), as a second-order quadrature of the exchange should. Gate 43 checks that shrink, at a capped step.
- [nobody asked] the v0+39 "−2e-5 whole-run leftover" was the one-ended (left-point) time sum; with the trapezoid it is 3–40×
  smaller on every grid. Nothing hidden on either side.
- Convergence with the honest scheme (E at 0.82): uniform 0.8490 / 0.9047 / 0.9469, gentle 0.8554 / 0.9024 / 0.9443, focused
  0.8499 / 0.8993 / 0.9407. The energy is NOT in the asymptotic range by N = 192 at t = 0.82 (orders 0.2–0.4); at t = 0.5 it is
  near first order. The peaks keep rising (215 at N = 192 focused). Same verdict as the flux-form study of v0+29, now without the
  hidden gain: the late-time sheet is under-resolved at 192.
