# v0+70 calls · committed alone and pushed alone, before any run

## Flags first
- **The two workers.** Each worker gets its own full copy of the folder and takes the next mutant from a shared queue; rows are put back in mutant order. I read the six gate lines: none names a fixed /tmp path (one uses mktemp), so two copies should not collide. The base run and the tracing stay in the first copy, as before.
- **The known-bad for the copies has to be forced, not hoped for.** Two workers that shared one copy would only clash when their writes interleave. So the known-bad pairs a CAUGHT mutant with a SILENT one, and a barrier makes both workers write their mutant before either runs. In one shared copy, both runs then see whichever mutant was written last, so exactly one row of each pair comes out wrong. With two copies and the same barrier, none does.
- **The machine control has to come from the same sitting.** Last turn showed the machine's speed moves by a third between turns. So the 50-mutant re-sample (recommendation 2) runs first, serially, each line alone. It gives this sitting's serial cost per line, and that predicts what a one-worker run would take now. The two-worker wall time is judged against that prediction, not against v0+69's.
- **"Fail if the order differs" is a noisy test, and I'm changing it.** With 50 mutants, the last three lines catch a handful each, so their order can flip on one mutant. What matters is cost. The check fails if the order in use costs more than 5% over the best greedy order of the 50. It also reports whether the two orders are identical, and names any lines that moved.
- **The Lean statement needs two hypotheses.** With ε = e/f, the rule (f + e)·q·D ≤ f·k·D + e·k·R is monotone in ε only for 0 < f and R < D. When rel > 1, a larger ε can be *better* (k = 1, q = 2, D = 1, R = 3: ε = 1 is caught, ε = 0 is not). The proof will not use omega, which pulls in propext and Quot.sound, nor Nat.mul_assoc, which pulls in propext.
- **check_clean.py does not change again.** The run's rows are compared with v0+69's, and the survivors' backing carries over row by row, as last turn.

## Calls
| # | call |
|---|---|
| H1 | the two-worker run: all 1283 rows equal v0+69's (kind, line, change, text, mark, outcome, line_sha, line_nsha, by) |
| H2 | known-bad: 5 (CAUGHT, SILENT) pairs with a barrier: in one shared copy, 5 rows come out wrong (one per pair); in two copies, 0 |
| H3 | the 50 fresh rows (seed 70): the order in use costs at most 5% over their own greedy order (AMBER: the two orders are identical) |
| H4 | known-bad: with 4ay's and 4bk's costs swapped in a copy of the 50, the greedy order changes, the moved lines are named, and the order in use costs more than 5% over it |
| C1 | the two-worker wall time is at most 0.65 × this sitting's predicted one-worker time (AMBER: under 12 minutes) |
| C2 | under two workers each row takes longer: the not-caught mean rises 10% to 60% over this sitting's serial estimate |
| L232 | `Mono.smaller_catches`: for 0 < f, R < D and e′·f ≤ e·f′, `rule e f k q R D = true → rule e′ f′ k q R D = true`; no axioms |
| L233 | control: ε = 1/10 catches a tenth at rel = 1/2, derived from `fifth_tenth_half` through the theorem, not by decide |
| L234 | KnownBad71: "ε = 1/4 catches whatever 1/5 does" (a tenth at rel 1/2) and "R past D is fine" (k = 1, q = 2, D = 1, R = 3, ε = 1 → ε = 0), both rejected by decide |
