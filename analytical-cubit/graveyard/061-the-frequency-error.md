# 061 · "S1's miss is a frequency error: a constant phase per step that a magnitude nudge can't produce" (v0+41 working hypothesis)
WHAT IT WAS: After fixed, random and plus all fell 200–600× short on v0+5 S1: dot5 applies exp(−iλΔt), and a constant rounding error in λ would give the same phase error every step, invisible to (1 + δ·s).
KILLED BY: a phase mode (out · exp(i·δ·s), fixed pattern), run on v0+5 and v0+7 at 32× (225 s, 255 s). S1: 254×, barely better than fixed (223×). v0+7 P1: 0.48×.
CAUSE: The error was again assumed to be ε·(1 + ‖H‖·Δt) in SIZE and only re-shaped in kind. Four shapes of the same size all miss by a similar factor, which says the size is what's wrong.
REPLACED BY: the gap hypothesis (eigenvector error ~ ε·‖H‖ / gap near a resonance), named as v0+42's first recommendation, not yet run.
WHY IT'S KEPT: It cost two runs and was killed within the turn that proposed it. Four failed shapes are the evidence that points at size.
