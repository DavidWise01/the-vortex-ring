# Calls v0+35 (2026-12-15) — WENO5 on the swirl only, multigrid in the lab, the width-aware fix in Lean
Written BEFORE any run. "mix" = WENO5-Z face rebuild for Γ, MC kept for η. Step-ups = steps where E2 rises (the v0+33 count).

| id | call | scored | stamp |
|----|------|--------|-------|
| X1 | uniform N = 96: mix keeps more energy at t = 0.82 than MC (0.8957) | 0.9036 vs MC 0.8957 (full WENO5: 0.9062 — mix keeps 75% of its gain) | LIT |
| X2 | uniform N = 96: mix has NO more step-ups than MC (3) | 4 vs 3: one NEW step-up, at t = 0.016, +3.4e-6 (same start transient as MC's three). Stopped there, as asked | DEAD |
| X3 | the loss map's swirl share falls under mix (MC: 84% of the loss at t = 0.5) | swirl share 0.836 → 0.791; swirl loss −13%, rolling loss +17%, total −8% at t = 0.5 | LIT |
| X4 | gentle N = 96: mix still steps up many times (equal-spacing weights on a stretched grid, as WENO5 did: 91) | gentle mix: 0 step-ups (E 0.9096 vs MC 0.9038). The 91 in v0+33 came from WENO5 on η, not on Γ | DEAD |
| G1 | the lab's JS multigrid matches the C multigrid to < 1e-9 relative (N = 48, t = 0.3, uniform and focused) | uniform 2.3e-16, focused 8.9e-15 (gate 38) | LIT |
| G2 | the lab's multigrid matches a converged SOR solve to < 1e-10 relative | 1.7e-12 (focused, t = 0.3) | LIT |
| G3 | Node N = 192 uniform to t = 0.82 with multigrid runs at least 2× faster than with SOR (Node SOR at 192: 156.5 s) | Node 192: SOR 155.5 s, MG 95.5 s = 1.63×; and SOR stepped energy up 9 times, MG 0 | DEAD |
| W1 | Lean: the width-aware middle candidate (weights from the three widths) reproduces 1, x and x² — every quadratic — on ANY widths p, q, s > 0 | WidthAware.exact_quadratic, any p q s (core Lean, simp + omega, numerals as repeated sums); den_pos; q3_repaired gives 1 exactly on Q3's cells | LIT |
| W2 | Lean: with p = q = s it reduces to the uniform p1 (−1, 5, 2)/6 | uniform_reduces: numerators −2, 10, 4 over 12 = (−1, 5, 2)/6 | LIT |

## Scored (after the runs)
X1 LIT · X2 DEAD · X3 LIT · X4 DEAD · G1 LIT · G2 LIT · G3 DEAD · W1 LIT · W2 LIT  →  6 LIT, 3 DEAD.
- The stop rule fired on the uniform grid (one new step-up at t = 0.016), so "Γ WENO5 · η MC" ships as a lab OPTION only;
  MC stays the default and nothing further was tuned. On the gentle grid the same option has no step-ups at all.
- The lab now defaults to multigrid (tol 1e-6) and its N slider reaches 384. In a headless browser N = 384 advances
  about t = 0.002 per second, so t = 0.82 takes several minutes; it runs, it is not quick.
