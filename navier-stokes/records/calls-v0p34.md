# Calls v0+34 (2026-12-15) — where the energy goes, a multigrid solve, what WENO5 is exact for
Written BEFORE any run. Loss map: at every face, the energy rate with the LIMITED face value minus the rate with the CENTRED one,
split between the two cells/corners it joins (swirl on cells, rolling on corners). "Sheet" = where |η| ≥ 50% of its peak.

| id | call | scored | stamp |
|----|------|--------|-------|
| E1 | at t = 0.5 (uniform N = 96, MC), more than half of the limiter's energy loss sits inside the sheet (|η| ≥ 50% of peak) | 0.147 at t = 0.5, 0.176 at t = 0.8: most of the loss is OUTSIDE the sheet | DEAD |
| E2 | the map's total accounts for at least 80% of the measured energy rate over the same step (the rest: time step) | 1.011 at t = 0.5, 1.021 at t = 0.8 (gate 37 at N = 48: 1.046) | LIT |
| E3 | the rolling (η) side loses more than the swirl (Γ) side | swirl −5.40e-2 vs rolling −1.06e-2 at t = 0.5: swirl loses 5× | DEAD |
| M1 | multigrid V-cycles reach the converged SOR answer (same discrete equation) to < 1e-10 relative on one solve, uniform AND focused | 6.6e-14 uniform (8 cycles), 4.7e-13 focused (15) — after two failed designs (point smoother stalled ×0.85/cycle on the focused grid) | LIT |
| M2 | full run with multigrid: energy at t = 0.82 differs from the fixed-sweep SOR run by < 1e-4 (that difference is SOR's under-solve) | uniform 2.7e-5, focused 2.0e-5; MG at tol 1e-6 vs 1e-11 differ by 3e-8, so the 2e-5 is SOR's under-solve | LIT |
| M3 | multigrid makes N = 384 uniform at least 5× faster than the SOR C run (C SOR at 384 not yet timed; Node took 2064 s) | C SOR 1677 s · MG tol 1e-11 811 s (2.1×) · MG tol 1e-6 438 s (3.8×; 4.7× against the Node run). Short of 5× | DEAD |
| Q1 | Lean: each of WENO5's three candidate formulas reproduces the face value of any quadratic from its cell averages (uniform cells) | WenoExact p0/p1/p2_quadratic, by omega on the ×12 averages | LIT |
| Q2 | Lean: with the linear weights 1/10, 6/10, 3/10 the combination reproduces any quartic (fifth order) | blend_quartic (×240 averages) + blend_is_weights (1 + 6 + 3 = 10) | LIT |
| Q3 | Lean: on a stretched set of cells the uniform formulas are NOT exact for a quadratic (what breaks) | stretched_breaks: widths 1,1,2,1,1, x², uniform p1 gives 2/3 where the face value is 1; KnownBad24 refuses both false claims (gate 2y) | LIT |

## Scored (after the runs)
E1 DEAD · E2 LIT · E3 DEAD · M1 LIT · M2 LIT · M3 DEAD · Q1 LIT · Q2 LIT · Q3 LIT  →  6 LIT, 3 DEAD.
- The loss sits where the SWIRL is steep (94.5% of the swirl loss in the top 10% |∇Γ| cells at t ≈ 0.80, loss-weighted mean
  r = 0.80, |z − ½| = 0.11), mostly outside the η sheet. The swirl side loses 5× more than the rolling side at t = 0.5, 3× at 0.8.
- The speed-up's SHAPE is right even though M3 is DEAD: MG/SOR time ratio ≈ 1.0 at N = 96 and 3.8 at N = 384 (tol 1e-6). Four
  times the cells, four times the advantage, as N³ against N² per step predicts. Projected ≈ 7.6× at N = 768 (not run: AMBER).
- [nobody asked] the fixed-sweep SOR is the inaccurate one: at N = 384 its energy steps UP 6 times; MG at either tolerance, 0 times.
  MG at tol 1e-6 and 1e-11 agree on E(0.82) to 1.1e-8; SOR is 1.2e-5 off them.
