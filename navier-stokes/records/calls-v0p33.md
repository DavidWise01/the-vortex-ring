# Calls v0+33 (2026-12-15) — a sharper face rebuild, a C port, signs of the real stencil
Written BEFORE any run. Baselines at t = 0.82 (flux carrying, RK3, ν = 0, can): uniform N = 96 MC E 0.8957, peak 56;
gentle N = 192 MC E 0.9429. The face rebuild under test is WENO5 with Z-weights (five-cell stencil, falls back to MC within
two cells of a wall). It is applied to both the swirl (cells) and the rolling (corners).

| id | call | scored | stamp |
|----|------|--------|-------|
| W1 | WENO5-Z uniform 96: E(0.82) ≥ 0.92 | 0.9062 (MC 0.8957): closes 22% of the gap to 0.9429 | DEAD |
| W2 | WENO5 96 does not beat gentle 192 | 0.9062 < 0.9429 | LIT |
| W3 | WENO5 keeps Σ rΓ < 1e-12 | −2.0e-14 | LIT |
| W4 | WENO5 energy never steps up, uniform 96 | 4 steps up (MC: 3 at the same settings). On the GENTLE grid WENO5 steps up 91 times (its weights assume equal spacing) | DEAD |
| C1 | C matches JS to 1e-9 | ≤ 1.5e-14 relative at every mark, MC and WENO5, uniform and focused | LIT |
| C2 | C ≥ 3× faster at N = 192 | solo: C 102.5 s, Node 156.5 s → 1.53×; at N = 96: 5.9 s vs 10.7 s → 1.81×; -Ofast 5.7 s | DEAD |
| S1 | Lean: all four stencil coefficients > 0 on any strictly increasing grid from the axis | StencilSigns P1–P4; one goal left open on the first build (0 ≤ 0 needed an explicit step) | LIT |

## Readings
- WENO5-Z at N = 96 uniform: energy 0.9062 vs MC 0.8957; peak at 0.5 is 90.7 vs 78.2, at 0.82 it is 82.9 vs 56.2 (+47%). Sharper, but
  most of the energy gap to a 4× finer grid remains. Again: the loss is not set by the order of the rebuild in smooth regions.
- [nobody asked] WENO5 on the gentle N = 96 grid: energy 0.913, peak 161 at t = 0.5 (MC gentle 120), but 91 up-steps, because the
  five-point weights assume equal spacing. A stretched-grid WENO would need its own weights. In the lab it is a toggle, labelled.
- The C port gives the same numbers as the JS to about 1e-15. It is only ~1.5–1.8× faster: the over-relaxed stream-function sweeps
  dominate, and they are serial and memory-bound, so a compiler can't do much with them. A real speed-up means a better solver
  (multigrid), not a different language.
Score: W2 W3 C1 S1 LIT · W1 W4 C2 DEAD. Caught by a control: 0. By a person: 0.
