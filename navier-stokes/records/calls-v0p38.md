# Calls v0+38 (2026-12-15) — where the exact candidates hand energy back, damping η where cells stretch, what the default gives up
Written BEFORE any run.

FLAG before any run (STOP-FLAG-INFORM on the recommendation itself): the equal-spacing candidates are NOT exact for straight lines
on stretched cells. Worked on paper: on cells of widths p, q, s (face at the right of q) the uniform middle candidate, applied to
the line b·x + c, gives c + b(p − 3q + 2s)/12. It is exact for lines only when p + 2s = 3q (equal cells qualify; the v0+34 Q3
cells 1, 2, 1 give −3b/12). The outer candidates: b(−2w1 + 3w2 − w3)/12 and b(−2w3 + 3w4 − w5)/12. So what the default
gives up is exactness for lines, not just quadratics; what it keeps is exactness for constants, and an error proportional to how
fast the width changes (second order on a smoothly stretched grid). Lean proves THAT instead (calls E1–E3).

| id | call | scored | stamp |
|----|------|--------|-------|
| P1 | focused N = 96, Γ WENO5 · η MC: at the steps where "width-aware (exact)" steps up, its loss map has a total > 0 there | no: the map total is NEGATIVE at every one of the 150 step-ups (mean −6.2e-4); never positive in t 0.10–0.30 | DEAD |
| P2 | the exact candidates' map has a POSITIVE (energy-raising) patch, and it sits where the grid stretches fastest in r (r ≈ 0.6–0.8) | no distinguishing patch: positive cells hold 44% (exact) vs 40% (width weights only) of |map|, both centred at r ≈ 0.68, peak r 0.78 | DEAD |
| P3 | the "width weights only" map has no positive total at any step in the same window (t 0.10–0.30) | never positive — but neither is the exact set's, so it separates nothing | LIT |
| D1 | an η damping ρ_t = κ_s·L_s ρ, L_s = the solve's L with each face weighted by how much the cells stretch across it (0 on a uniform grid), keeps L_s symmetric and non-positive (gate) | weighted asymmetry 4e-14, ⟨x, L_s x⟩ < 0 (gate 41); one-row 1.3× known-bad 2.6 caught | LIT |
| D2 | full WENO5 + width weights only + that damping reaches 0 step-ups on gentle AND focused N = 96 for some κ_s ≤ 1e-3 | κ_s = 1e-4: 0 step-ups on both (gentle 0.9055, focused 0.9047); smallest per grid: gentle 3e-5, focused 5e-5 | LIT |
| D3 | at that κ_s the energy at 0.82 is still above Γ WENO5 · η MC's (gentle 0.9088, focused 0.9083 with width weights only) | gentle 3e-5: 0.9096 > 0.9088 yes; focused 5e-5: 0.9070 < 0.9083 no — damping η costs more than MC on η there | DEAD |
| E1 | Lean: each equal-spacing candidate is exact for constants on any widths | const_exact | LIT |
| E2 | Lean: on any widths the middle candidate's line error is exactly b(p − 3q + 2s)/12 (and the outer two likewise) | p0_line, p1_line, p2_line (any widths) | LIT |
| E3 | Lean: it is exact for every line ⇔ p + 2s = 3q; the Q3 cells (1, 2, 1) fail it | p1_line_iff; q3_line_fails | LIT |

## Scored (after the runs)
P3 D1 D2 E1 E2 E3 LIT · P1 P2 D3 DEAD  →  6 LIT, 3 DEAD.
- The cause, located — not where I called it. [nobody asked] Energy budget over t 0.1–0.3 (N = 96, MC, multigrid):
  actual ΔE minus ∫(loss map) dt = uniform +6.4e-5, gentle +1.5e-4, focused +2.1e-4. Not the time step (cutting dt 2× and 4× leaves
  the rise per unit time unchanged), not the ψ tolerance (1e-6 vs 1e-11 identical), and with ARAKAWA carrying of η it is −1.2e-6.
  So the centred FLUX-FORM carrying of η makes energy on stretched cells, about 2e-4 over that window on the focused grid, for
  every face rebuild alike. The exact candidates damp less (map −1.5e-4 vs −2.6e-4), so that hidden gain shows through as
  step-ups; the equal-spacing ones damp just enough to hide it. Gate 41 keeps this measurement.
- Stretch-confined damping on η removes the step-ups, but on the focused grid it costs more energy than using MC on η.
