# Calls for v0+4 (2026-12-10), written before any code
## 1. Uneven grid steps: Δr across, Δz along, ratio ρ = Δr/Δz, κ = νΔt/Δr²
- U1 each height neighbour pulls ρ², so the safe step is κ ≤ 1 / (8i²/(4i²−1) + 2ρ²). At the axis: 3/(8 + 6ρ²). ~85%
- U2 still the reciprocal-sum rule: 1/κ = 1/(3/8) + 1/(1/(2ρ²)), at every radius and every ρ. ~85%
- U3 tall cells (ρ → 0) give back the radial-only 3/8; flat cells (ρ large) are ruled by the height. ~90%
- U4 stability stays at the plain-heat value 1/(2 + 2ρ²), above the safe step: the axis still costs only the
  no-new-dent guarantee. ~60%
## 2. The water carrying itself (the nonlinear term), on a ring, 1D (the Burgers model)
- N1 written the "skew" way, (1/3)[u·δu + δ(u²)], the carrying term moves energy around the ring but makes none:
  Σ u·(that) = 0 exactly, every ring, every state. ~85%
- N2 written either plain way alone (u·δu, or δ(u²)/2), it does NOT conserve energy: a small integer ring is a
  witness. ~85%
- N3 with no friction, a smooth sine wave steepens and its slope blows up near t = 1 (for u = sin x). ~80%
- N4 with friction the slope stays bounded; the bound shrinks as friction grows. ~80%
## 3. The ad template
- A1 a builder that reads the newest ad and fills structural slots will build a correct ad first try. ~60%

## SCORED after the runs (appended; calls above untouched)
- U1 HIT: 3/(8+6ρ²) at the axis, 5,600 exact cases, 0 failures; Lean Uneven.weights_fill_D + floor/ceiling for all p, q
- U2 HIT: reciprocal-sum rule exact at 800 radii × 7 ratios
- U3 HIT: ρ = 1/1000 gives 0.375000; ρ = 1000 within 1e-6 of the height limit; Lean tall_cells_give_three_eighths
- U4 HIT, with a margin: stability 0.4088 vs 0.4000 (ρ = 1/2), 0.1027 vs 0.1000 (ρ = 2) on 10x10 grids —
  2-3% above plain heat, the same finite-grid excess seen before (it shrank to < 1% at 20x20 for ρ = 1)
- N1 HIT: 0 of 1,900 integer rings; proved in Lean for EVERY ring size (Carry.carrying_makes_no_energy)
- N2 HIT: plain alone leaks in 1,875/1,900, flux alone 1,875/1,900, always equal and opposite
- N3 HIT where a grid can see it: slope 2.00 at t=0.5, 4.87 at t=0.8 (exact 2, 5). Near t=1 the grid caps it:
  t=0.95 gives 12.97 / 16.15 / 18.37 on 256 / 512 / 1024 points, closing on 20. My first test threshold
  demanded 20 ± 8% from 256 points — a wrong test, rewritten after it failed (recorded, not hidden)
- N4 HIT: steepest slope 21.08 / 8.19 / 3.71 for ν = 0.02 / 0.05 / 0.1; energy never rose
- A1 MISS: the builder refused its first two real specs (reused label, reused checkbox) before it built
