# sor-made-the-early-step-ups  (a diagnosis, v0+33 to v0+35, corrected v0+36)
WHAT IT WAS   The reading that the 3–4 energy step-ups in the first steps (t ≤ 0.016) came from the face rebuild: v0+35 fired its
              stop rule on Γ WENO5 · η MC because it had 4 against MC's 3.
KILLED BY     S1–S3 and the multigrid runs: with multigrid, MC and Γ WENO5 · η MC both have 0 step-ups on uniform N = 96. Under
              SOR, smaller first steps made MORE step-ups (5 and 4), which is what an under-solved ψ does, not a limiter.
CAUSE         The fixed sweep budget leaves ψ under-solved while the ring is set down and ψ changes fastest.
REPLACED BY   Gate 39's step-up check: multigrid 0, fixed-sweep SOR > 0 (known-bad).
WHY IT'S KEPT The stop rule was right to fire on what it saw. What it saw was the solver. A rule tells you to stop, not why.
