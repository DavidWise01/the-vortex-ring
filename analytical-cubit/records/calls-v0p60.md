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

# Scores · appended after the runs (the calls above were committed alone as 5e3a64d and pushed alone; GitHub's log: 2026-12-21T01:22:12Z)
| # | result | measured |
|---|---|---|
| N1 | **held** | REACH reworded ("the missing half, sliced at 4 or cut at 119, and a named list read from outside the temp dir"): its verdict name is now its whole label. scripts/verdict_names.py --check on v0+60's real log: 161 names, 0 collisions, 4 cut names, each listed in records/cut-names.txt. On v0+59's log it fails, naming REACH |
| N2 | **held** | the name check's self-test: two labels sharing an opening before a colon (1 collision, 2 unlisted cut names), one new cut name, a listed whole label changed: each fails; the control passes. Run on a log holding its own first label, it named that label too: cut at a quoted colon (115) |
| N3 | scored after CI | (v0+60b below) |
| S1 | **held**, at the floor | v0+59's 70 followed into the new record by line text and change: 10 caught by the gate now, 56 still alive, 4 not found. The 4 sit on two lines I edited to add the second case's conditions (the shorter's `leaf` line, the verdict self-test's `ok` line), so their mutants are new ones |
| S2 | **held** (2) | 104 own-fixture survivors, each measured on both fixtures: 102 the same on both, 2 apart, 0 different on both. Both apart rows are fixture 2's own choice of row: `rows16[-1]` made `rows16[-2]` or `rows16[0]`. The table flips that other row, and its which-row check reads the same variable, so the test still passes. Named with the reason in records/apart-v0p60.json, not killed |
| S3 | **held** | tests/fixture_trips_v0p60.py --self-test: a row that is the same on fixture 1 and has other rows on fixture 2 is "apart"; the original against itself is "same"; different on both is "different" |
| S4 | **held** | of the 102 same on both: 74 data (constants and floats: a fixture's own value or size), 28 logic (arithmetic and logic operators, mostly `and → or` in conjunctions that are all true on a passing run) |
| K1 | **broke** | 826 mutants took 1522 s, over 20 minutes. The second cases add 132 mutants (694 → 826), and every mutant runs them |
| L202 | **held** | `Chain.finer_sees_trans`: no axioms (by Refine.finer_sees with f ∘ g) |
| L203 | **held** | `Chain.count_blind` (by rfl) and `Chain.rows_see` (by decide): no axioms |
| L204 | **held** | KnownBad61: errors 2, by-decide 2 (gate line 2bi) |

**[nobody asked]** The first second-fixture for the shorter self-test planted every precision class at 1000.0. Residual's tolerance (an absolute 1e-14) is under one float step there (1.1e-13), so a move of twice it doesn't exist and the self-test failed. Moved to 0.5 (114). check_clean's adjusted score fell from 81.3% to 80.0%: the second cases add mutants faster than they kill old ones.

## GATE
GATE: PASS, 827 lines. Verdicts, as a multiset: +13 −7, each reviewed. Added: CALLS ORDER v0p60, WITNESS v0p60, MARKER 5e3a64d, the name check's self-test, the two-fixture measurement's self-test and its follow line, KINDS10 with its self-test and check_clean row, and REACH, the shorter, the verdict and the table self-tests under their new words. Removed: the three KINDS9 rows (carried to KINDS10) and those four self-tests' old words. Record 417 → 423. Untracked: 3, all named. On the real log: VERDICTS PASS; both flips caught; FRAME, UNTRACKED and TABLE self-tests PASS; the fixture log round-trips (423), REPORT: no number moved, LABELS PASS (84); VERDICT NAMES PASS. Whole-log diff against v0+59: every difference is this turn's. 3b: 711 → 714, Chain's 3. check_clean's score: 657 / (826 − 5) = 80.0%.
records/ci-expect-v0p57.json was rewritten in a clean checkout of this commit's files (the workflow included) against this gate's log: CI EXPECT PASS, its self-test PASS, COVER PASS.

## v0+60b · CI
Run 50712807167 on 9416b04 (message checked for skip markers before committing: none). Both jobs passed, on Intel(R) Xeon(R) 6975P-C and Intel(R) Xeon(R) Platinum 8370C. In each job's log: GATE: PASS; VERDICTS: PASS (423); KINDS10: PASS; MACHINES CHECK: PASS; UNRUN: PASS; WITNESS v0p60: held; CI EXPECT: PASS. And the new step: **VERDICT NAMES: PASS (161 names · collisions 0 · cut names 4, each listed in records/cut-names.txt: True)**, with its self-test PASS, in both jobs.
| N3 | **held** | CI ran the name check on its own /tmp/gate.log in both jobs: PASS, the same line as mine |
Harvests afterwards: unrun — 22 push heads since v0+54's calls, only the acknowledged ed9a65b without a run. Witness — v0p60 held, and the live compare matches (173 pushes). ci_watch PASS. MACHINES CHECK: PASS (7 CPU models reproduced, 0 disagreements, read 84 of 84 runs since the pin).
