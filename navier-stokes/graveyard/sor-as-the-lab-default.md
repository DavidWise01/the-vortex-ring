# sor-as-the-lab-default  (v0+24 to v0+34, replaced v0+35)
WHAT IT WAS   The lab's ψ-solve: SOR with ω = 2/(1+3/N) and a FIXED number of sweeps per stage (60·N/96), started from the
              last answer.
KILLED BY     G3 and v0+34's T-384 runs. The fixed sweep count leaves an error that grows with N: at N = 192 the energy
              stepped UP 9 times, at N = 384 6 times; multigrid at tol 1e-6, 0 times at both. Gate 38's known-bad keeps it as
              the thing a run with the wrong solver must be told apart from (6.4e-5 at N = 48).
CAUSE         SOR needs about N sweeps to move information across the grid; a budget proportional to N keeps the error level
              roughly fixed in sweeps but not in size, and the error is not energy-neutral.
REPLACED BY   Multigrid, tol 1e-6 (default; SOR still on a button for comparison).
WHY IT'S KEPT Every lab result from v0+24 to v0+34 was made with it. Its error is 1e-5 in energy at N = 96–384: small against the
              8–10% smearing loss, so those results stand, but the step-up counts in them include SOR's share.
