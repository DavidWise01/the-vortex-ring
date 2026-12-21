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

# Scores · appended after the runs (the calls above were committed alone as 19fe6f7 and pushed alone; GitHub's log: 2026-12-21T03:17:58Z)
| # | result | measured |
|---|---|---|
| A1 | **held** (2 of 2) | the table self-test's second plant now expects the last table verdict in `table_verdicts(base)` whose 16x word is PASS; `rows16[-1]` made `rows16[-2]` and `rows16[-0]` are both CAUGHT in v0+61's record. Two survivors are left on that line, the replace count 1 → 2 (one occurrence per line, so the same) and `base[last + 2:]` (drops the line after the last table row, which carries no verdict); both are measured the same on both fixtures |
| A2 | **held** | tests/conjuncts_v0p61.py --self-test: a copy with `rows16[-2]` exits 1; the unchanged copy exits 0 |
| C1 | **held** (15 of 28) | each logic survivor run with one fault at a time, each fault on the k-th child run only (output@k, counts@k, which@k), plus frame, length and zero faults. 15 killed: 12 exit 0 where the fault alone fails, 3 fail too but print something else. 13 named with their reason. 0 neither. The first measurement left 4 with neither: its zero fault edited the line under test, and it listened only for exits (117) |
| C2 | **held** | the table's `ok &= rc == want and same and counts == mv` with its second `and` made `or`: under counts@2 (run 2, "one row's 16x PASS made FAIL") the original exits 1 and the mutant exits 0 |
| C3 | **held** | the arithmetic survivors: 6, not the 7 I flagged. 0 killed; each named (± is symmetric under within's abs; an outside move only made bigger) |
| K1 | **held** | 828 mutants in 1562 s, under 30 minutes, on the first try |
| L205 | **held** | `Reach.unread` (rfl) and `Reach.unread_any`: no axioms |
| L206 | **held** | `Reach.read_sees` (by decide): no axioms |
| L207 | **held** | KnownBad62: errors 2, by-decide 2 (gate line 2bj) |

**[nobody asked]** Following v0+60's 104 survivors into this record: 17 are caught now (the 2 apart and 15 others on the table and untracked lines), 87 still alive, 0 not found. 7 of the fault slots land on no checked child run (which@5–8, counts@7–8, output@8): no mode checks that many runs' rows, so those faults are never noticed and never used.

## GATE
GATE: PASS, 840 lines. Verdicts, as a multiset: +8 −3, each reviewed. Added: CALLS ORDER v0p61, WITNESS v0p61, MARKER 19fe6f7, the conjuncts self-test, the follow line, KINDS11 with its self-test and check_clean row. Removed: the three KINDS10 rows (carried to KINDS11). Record 423 → 428. Untracked: 3, all named. On the real log: VERDICTS PASS; both flips caught; FRAME, UNTRACKED and TABLE self-tests PASS; the fixture log round-trips (428), REPORT: no number moved, LABELS PASS (84); VERDICT NAMES PASS (166 names, 0 collisions, 4 cut names listed). Whole-log diff against v0+60: every difference is this turn's. 3b: 714 → 717, Reach's 3. check_clean's score: 661 / (828 − 5) = 80.3% (v0+60: 80.0%).
records/ci-expect-v0p57.json was rewritten in a clean checkout of this commit's files against this gate's log: CI EXPECT PASS, its self-test PASS.

## v0+61b · CI
Run 50726143379 on 112034b (message checked for skip markers before committing: none). Both jobs passed, on AMD EPYC 9V74 80-Core Processor and Intel(R) Xeon(R) 6975P-C. In each job's log: GATE: PASS; VERDICTS: PASS (428); KINDS11: PASS; VERDICT NAMES: PASS (166 names, 0 collisions); CI EXPECT: PASS; MACHINES CHECK: PASS; UNRUN: PASS; WITNESS v0p61: held.
Harvests afterwards: unrun — 25 push heads since v0+54's calls, only the acknowledged ed9a65b without a run. Witness — v0p61 held, and the live compare matches (176 pushes). ci_watch PASS. MACHINES CHECK: PASS (7 CPU models reproduced, 0 disagreements, read 86 of 86 runs since the pin).
