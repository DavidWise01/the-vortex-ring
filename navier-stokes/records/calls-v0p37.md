# Calls v0+37 (2026-12-15) — width-aware smoothness indicators, the step-up recount, the exact blend in Lean
Written BEFORE any run. "Full width-aware" = width-aware candidates and linear weights (v0+36) PLUS smoothness indicators
β_k = Σ_{l=1,2} ∫ over the central cell of Δx^(2l−1) (d^l p_k/dx^l)² dx, computed from each candidate's actual quadratic on
the actual widths (the Jiang–Shu definition; on equal cells it is exactly the 13/12, 1/4 formulas).

| id | call | scored | stamp |
|----|------|--------|-------|
| B1 | on equal cells the width-aware indicators equal the 13/12, 1/4 formulas to < 1e-12 relative (gate) | 1.1e-14 (gate 40, random data, both directions) | LIT |
| B2 | gentle N = 96, Γ WENO5 · η MC, full width-aware: step-ups fall from 81 to 0 | 81 → 77 | DEAD |
| B3 | focused N = 96, Γ WENO5 · η MC, full width-aware: step-ups fall from 150 to under 16 (equal-spacing's count) | 150 → 140 | DEAD |
| B4 | gentle N = 96, full WENO5, full width-aware: step-ups fall below 98 (equal-spacing's) | 120 → 116, still above 98 | DEAD |
| R1 | recount with multigrid (N = 96): uniform full WENO5 has 0 step-ups (SOR said 4) | 0 (SOR said 4) | LIT |
| R2 | focused full WENO5 has fewer step-ups than gentle full WENO5 (98) | 157 — MORE than gentle's 98 | DEAD |
| R3 | Arakawa + RK3 + κ = 3e-4, can and smoke, uniform and focused: still 0 step-ups with multigrid (SOR said 0) | 0 in all four (can/smoke × uniform/focused) | LIT |
| R4 | of the SOR-era nonzero counts (3, 4, 9 at N = 192, 91), every one except the gentle WENO5 one goes to 0 | uniform MC 3 → 0, uniform WENO5 4 → 0, N = 192 MC 9 → 0 (v0+35 Node run); gentle WENO5 91 → 98 stays | LIT |
| L1 | Lean: the width-aware outer candidates p0 and p2 are exact for quadratics on ANY widths (the middle one was W1) | WenoBlend.p0_exact, p2_exact (any widths; core Lean) | LIT |
| L2 | Lean: with WenoZ weights for any inputs, the blend of the three candidates is exact for quadratics on any widths | WenoBlend.blend_exact: any widths w1…w5 > 0, any quadratic, WENO-Z weights for any β ≥ 0, τ, ε > 0, d > 0 | LIT |

## Scored (after the runs)
B1 R1 R3 R4 L1 L2 LIT · B2 B3 B4 R2 DEAD  →  6 LIT, 4 DEAD.
- The indicators were not the cause. [nobody asked] Split test, focused N = 96, Γ WENO5 · η MC, multigrid:
  width-aware candidates + equal-spacing linear weights 145 step-ups; equal-spacing candidates + width-aware linear weights 0.
  The width-aware CANDIDATES make the step-ups. Their exactness changes how much each candidate damps; the linear weights don't.
- "Width weights only" (equal-spacing candidates, width-aware linear weights) on Γ WENO5 · η MC: 0 step-ups on uniform, gentle
  AND focused (N = 96, and gate 40 at N = 48). It passes the stop rule everywhere, so it is the lab default now, on every grid.
  It is NOT exact for quadratics on stretched cells (the candidates aren't); that trade is the point of this turn.
- Full WENO5 (η too) still steps up on stretched grids whatever the weights: gentle 96–120, focused 152–184. That problem is η's.
- The SOR-era counts that were the solver's: 3, 4 and 9 (all → 0). The one that was not: gentle WENO5 91 (→ 98).
