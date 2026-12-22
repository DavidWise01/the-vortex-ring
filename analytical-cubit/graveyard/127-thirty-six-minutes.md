# 127 · call K1: "the mutation run finishes in under 36 minutes" (v0+67)
WHAT IT WAS: the budget I called for check_clean's mutation run, after v0+66's 2024 s for 956 mutants.
KILLED BY: the run itself: 998 mutants in 2324 s, 38.7 minutes.
CAUSE: 42 more mutants, and the new probes sit on the class lines, which run once per class in both sweeps (9 classes, twice) for every mutant the self-test executes. The cost grew faster than the count. I scaled by the count alone.
REPLACED BY: nothing yet. The next turn that changes check_clean should call the run by measured cost per mutant on the class lines, or move the class sweep's heavier probes behind a mode the gate runs once.
WHY IT'S KEPT: the ledger is meant to say what a turn costs before it's spent. A cost call that only extrapolates the count will keep missing.
