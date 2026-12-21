# v0+60 calls · committed alone and pushed alone, before any run

## Flags first
- **REACH is not the only cut name.** In v0+59's real log, 5 verdict names are cut at a ": " inside their parenthesis: REACH, CALLS ORDER SELF-TEST, WITNESS SELF-TEST, PUSH RULES SELF-TEST and VARIANT VERDICT SELF-TEST. None of them collide today. I'll reword REACH, as asked. Renaming the other 4 would rename 4 tracked verdicts for no gain, so they go on a named list of known cut names. The new check fails on a collision **and** on any cut name that isn't on that list, so a fifth can't appear unnoticed.
- **The check needs a finished log.** The gate can't read its own log while it's still being written. So the name check runs in CI on /tmp/gate.log (a new workflow step) and post-gate on my log. Inside the gate, only its self-test runs, on made-up logs.
- **A second fixture can't see some of the 70.** Most of the 70 "same" survivors are changes to a fixture's own data: a planted value, a length of 130, a base of 10.0. A different fixture doesn't run that data, so it can't tell those apart by construction. A second fixture can only separate mutants in the test's *logic*: its loops, comparisons and `and`s. So I'll split the 70 into **data** and **logic**, and report each half on its own.
- **Where the second fixture goes.** Into each self-test, as one more planted case that always runs. Table: the last 16x row flipped (another row). Untracked: the first named line removed (another row). Verdict: two flipped (another size). Frame: the first two lines dropped (another size). Shorter: a list two short, and every class's tolerance at 1000.0 instead of 10.0 (another size). CC_DETAIL tags these cases' lines `[f2]`, so the measurement can compare each fixture on its own.

## Calls
| # | call |
|---|---|
| N1 | after rewording, REACH's verdict name is its whole label. On v0+60's real log the name check finds 0 collisions, and exactly the 4 listed cut names |
| N2 | known-bad: two different self-tests whose labels share an opening before ": " fail the name check; so does one new cut name not on the list; a control log passes |
| N3 | CI runs the name check on its own log and it passes on both machines |
| S1 | with the second cases in place, at least 10 of the 70 are caught by the gate |
| S2 | of the 70, every survivor still alive is re-measured on both fixtures; at most 5 come apart (the same on one fixture, different on the other), and each is named |
| S3 | known-bad: a measurement row that is the same on fixture 1 and different on fixture 2 is classified **different** |
| S4 | of the survivors still the same on both fixtures, more than half are data (a fixture's own value), not logic |
| K1 | check_clean's mutation run finishes in under 20 minutes, on the first try |
| L202 | `Chain.finer_sees_trans`: if v₁ = f ∘ v₂ and v₂ = g ∘ v₃, a test separating p and q through v₁ gives one through v₃; no axioms |
| L203 | control: two programs that move the same number of rows but different rows (named[-1] vs named[-2]) give the same count and different rows (by decide) |
| L204 | KnownBad61, "a count tells which row moved": 2 claims, both rejected by decide |
