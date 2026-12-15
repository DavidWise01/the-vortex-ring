# point-smoother-multigrid  (v0+34, built and replaced in the same turn)
WHAT IT WAS   The first multigrid ψ-solve: V-cycles with point Gauss–Seidel smoothing, then the same with finite-volume weighted
              restriction (w = h·k/r) added.
KILLED BY     The converged-SOR comparison (M1). Uniform grid: residual ÷12 per cycle, fine. Focused grid: ÷1.18 per cycle, and
              still 1.3e-4 off after 40 cycles. Gate 36 keeps it as the known-bad (1.7e-5 after 40 cycles at N = 48).
CAUSE         The focused grid's cells are long and thin near the sheet (aspect ratios up to ~6). A point smoother only damps
              wiggles that are short in BOTH directions; wiggles short across the thin side and long along it survive smoothing
              and are too short for the coarse grid to see. Neither level removes them.
REPLACED BY   Alternating line Gauss–Seidel: solve every z-line exactly (a tridiagonal), then every r-line. ÷4 per cycle on the
              focused grid, ÷20 on uniform, and 4.7e-13 from converged SOR.
WHY IT'S KEPT The weighted restriction looked like the fix and wasn't. The grid's shape decides the smoother, not the transfer.
