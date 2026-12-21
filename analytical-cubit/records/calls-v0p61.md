# v0+61 calls · committed alone and pushed alone, before any run

## Flags first
- **"Independent of the variable that picks it."** Fixture 2 picks its row as `rows16[-1]`, and its which-row check reads the same `last`. The fix reads the expected row from somewhere else: the last table verdict in the base log whose 16x word is PASS, taken from `table_verdicts(base)`, never from `rows16`. A mutant on `rows16[-1]` then moves the plant and not the expectation.
- **A case with exactly one part false needs a fault in the child, not a new input.** The 21 `and → or` survivors sit in conjunctions like `rc == want and same and counts == mv and right`. On a passing run every part is True, so `and` and `or` agree. A different input doesn't change that. What separates them is a run where **one** part is False and the others True. That means a copy of check_clean with exactly one fault: output changed but exit kept (`same` False), counts changed (`counts == mv` False), the which-row list changed (`right` False), or a diff that lies. Each self-test must fail on each fault. The mutant that weakened that `and` passes, and that kills it. That's a higher-order test (a fault plus a mutant), run once per survivor and recorded, as the targeted kills have been since v0+58.
- **Some parts can't be false alone.** `same` compares the child's exit code too, so changing the exit always makes `rc == want` and `same` False together. A fault in `diffs` breaks both the list check and the leaf checks downstream. Where no single-part fault exists, the survivor is named, with the parts that fall together.
- **The 7 arithmetic ones** (out of the 28, e.g. `10.0 + tol / 2` made `10.0 - tol / 2`) aren't conjunctions. `within` takes an absolute difference, so ± is symmetric. And an "outside" move only has to be at least twice the tolerance, so making it bigger changes nothing. I expect no fault to kill them; they'll be named.

## Calls
| # | call |
|---|---|
| A1 | with the expected row read from `table_verdicts(base)`, both v0+60 apart survivors (`rows16[-2]`, `rows16[0]`) are caught by the gate |
| A2 | known-bad: a copy with `rows16[-2]` fails the table self-test; the unchanged copy passes |
| C1 | of check_clean's logic survivors on the new source, at least half are killed by a one-part fault; every other one is named with the parts that fall together |
| C2 | known-bad: the table's `ok &= rc == want and same and counts == mv` with its second `and` made `or` is killed by the counts fault |
| C3 | the arithmetic survivors among them: 0 killed by any fault, each named (symmetric under `within`'s abs, or an outside move only made bigger) |
| K1 | check_clean's mutation run finishes in under 30 minutes, on the first try |
| L205 | `Reach.unread`: a test that reads only fixture 2 answers the same for any change to fixture 1; no axioms |
| L206 | control: a test that reads fixture 1 answers differently when fixture 1 changes (by decide) |
| L207 | KnownBad62, "a second fixture catches a change to the first fixture's own value": 2 claims, both rejected by decide |
