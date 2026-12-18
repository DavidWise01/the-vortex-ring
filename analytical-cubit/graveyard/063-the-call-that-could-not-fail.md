# 063 · call G3, "the felt amplification stays ≤ 1 at every step" (v0+42)
WHAT IT WAS: A call written before the run, to be checked on every logged dot5 step: (‖H‖/g)·min(gΔt, 2) ÷ (‖H‖Δt) ≤ 1.
KILLED BY: reading it while writing the logger. The ratio simplifies to min(gΔt, 2)/(gΔt), which is ≤ 1 for every g > 0. No data could break it.
CAUSE: I turned the flag's derivation into a "measurement" of that same derivation. It's the same mistake the Lean linter catches as a tautology, made in a calls table where no linter runs.
REPLACED BY: R1/R2, the 40-digit referee: a test whose outcome was not known in advance.
WHY IT'S KEPT: A calls table can carry a hollow call as easily as a proof can carry a tautology. Score it hollow, don't count it as held.
