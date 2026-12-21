# v0+62 calls · committed alone and pushed alone, before any run

## Flags first
- **v0+61's "7 slots land on nothing" was partly an artifact of how it was counted.** The fault measurement stopped at a survivor's first kill and tried faults only in the modes where survivors sat, so "noticed" was filled in patchily. I'll measure the full matrix instead: every fault, alone, in every self-test mode. A slot lands on nothing only if no mode notices it. Two causes stay real. No mode has 8 child runs, so k = 8 can't land anywhere. And several runs check counts but not rows: table runs 1–4; untracked runs 5–7; the verdict and verdict-flip runs.
- **Rows checked without the 116 mistake.** Each new rows check reads its expectation from somewhere other than the variable that made the plant:
  - table, one row and six rows: the expected rows are the first PASS table verdicts in `table_verdicts(base)`, with PASS made FAIL;
  - untracked, seven long lines: the new lines are exactly `set(body) − set(base)` (the planted body against the base, not `longs`);
  - untracked, six missing: the missing lines are what the .named file holds and the record doesn't, read back from the file;
  - untracked, outside the temp dir: nothing moved;
  - verdict and verdict-flip: every row that left says LIT (or cleared), every row that arrived says DEAD (or NOT cleared), and they pair up one for one.
- **A reason becomes a claim about parts.** Each named reason is turned into an assertion that runs: a copy of check_clean that prints the reason's parts at its line, run under every fault in the family. "Falls together" means the parts are equal (both True or both False) under every fault. "Equivalent" (± under an absolute value, an outside move only made bigger) is checked directly on `within`, read from check_clean's own source, over every precision class and a grid of moves. If a claim ever fails, its survivors lose "named" and KINDS12 fails.
- **The shorter self-test needs one more fault in its family.** 83's reason speaks of "a diff that lies on equal records", which no fault in v0+61's family makes. I'll add it (`lies`).

## Calls
| # | call |
|---|---|
| R1 | all 13 named reasons become claims that run, and all 13 hold under the shorter's fault family (length, zero, lies) and the value grid |
| R2 | known-bad: an extra fault that makes only line 83's second part False (a length change reported as 'len' on the first such diff only) breaks 83's claim, and KINDS12 marks 83's two survivors unbacked |
| R3 | the claims run in the gate (a gate line), not only once into a record |
| S1 | with the new rows checks and k capped at each mode's run count, the full matrix has 0 slots that land on nothing |
| S2 | known-bad: a copy whose untracked self-test ignores run 6's rows shows which@6 landing on nothing in untracked |
| S3 | the new rows checks kill at least 3 of check_clean's current survivors; KINDS12 open 0 |
| K1 | check_clean's mutation run finishes in under 35 minutes, on the first try |
| L208 | `AndOr.agree_both_true` and `AndOr.differ_one_false`: for Bools, a && b = a ‖ b when both are true, and differs when exactly one is; no axioms |
| L209 | control: `AndOr.agree_both_false`: with both false they agree again |
| L210 | KnownBad63, "and and or agree whenever one part is false": 2 claims, both rejected by decide |

# Scores · appended after the runs (the calls above were committed alone as a8f2655 and pushed alone; GitHub's log: 2026-12-21T12:20:53Z)
| # | result | measured |
|---|---|---|
| R1 | **held** | every survivor no fault kills is backed by a claim that runs: mask-83 (2 survivors), mask-85 (2), classes-104 (3), classes-108 (2), classes-109 (3), and implied-322 (1, a survivor in the new rows_paired helper). All hold. One of v0+61's 13 (line 97) is now killed outright, by the new `lies` fault (output). That leaves 12 of the 13 claimed, plus the new one |
| R2 | **held** | a fault that reports 'len' on the first length diff only makes line 83's second part False and the first True: mask-83 is broken. KINDS12's self-test: a claimed survivor whose claim stops holding falls to R5-same-logic, not backed |
| R3 | **held** | `conjuncts_v0p62.py --claims` runs inside gate line 4cd. The claims are evaluated live every gate, not read from the record |
| S1 | **held**, with a caveat | 49 slots (k capped at 7: no mode has 8 runs), 112 (mode, slot) pairs, each run alone and compared by exit and output against no fault: **0 slots land on nothing**. But 12 pairs aren't noticed in their own mode: untracked runs 1–4 never read the verdict rows (left, arrived), run 4 never reads new, and the table's run 5 reads only the row that left (arrived, new, missing unread). Each slot is still noticed in another mode, which is what S1 asked. The 12 are named in records/conjuncts-v0p62.json |
| S2 | **held** | an untracked self-test that ignores run 6's rows (in its verdict and its printed count): which@6 lands on nothing there; unchanged, it's noticed |
| S3 | **held** (16) | 16 of v0+61's 102 own-fixture survivors are caught by the gate now (81 alive, 5 on lines I edited) |
| K1 | **held** | 898 mutants in 1691 s, under 35 minutes, on the first try |
| L208 | **held** | `AndOr.agree_both_true` (rfl) and `AndOr.differ_one_false` (revert, cases, decide): no axioms. A first proof by `simp_all` used propext; replaced |
| L209 | **held** | `AndOr.agree_both_false` (rfl) and `AndOr.agree_iff` (and = or ↔ a = b): no axioms |
| L210 | **held** | KnownBad63: errors 2, by-decide 2 (gate line 2bk) |

**[nobody asked]**
- The first fault measurement left 7 survivors with nothing behind them. which@k put an extra row into all four lists at once, so a check of one list couldn't be told from a check of all four (119). It's now four one-list faults.
- The first implied-322 claim required at least 5 calls to rows_paired. The table short-circuits it when its rows are already wrong, so the claim now also runs on the verdict self-test and requires that its first part was False at least once.
- The first full gate FAILED on gate line 4by. v0+59's known-bad (six other rows flipped) assumed the table self-test would still pass, and v0+62's which-rows check now fails it outright. The known-bad now accepts either outcome, and the gate was rerun.
- v0+61's C2 called its mutant "the second `and` made `or`". The label "(2 ×)" means both `and`s, flipped at once (118).
- The CONJUNCTS self-test's verdict words include "broke", because its line says "mask-83: broken". It's tracked as printed.

## GATE
GATE: PASS, 854 lines, on the second run. The first failed on 4by, above. Verdicts, as a multiset: +9 −3, each reviewed. Added: CALLS ORDER v0p62, WITNESS v0p62, MARKER a8f2655, CLAIMS v0+62, the CONJUNCTS v0+62 self-test, the follow line, KINDS12 with its self-test and check_clean row. Removed: the three KINDS11 rows (carried to KINDS12). Record 428 → 434. Untracked: 3, all named. On the real log: VERDICTS PASS; both flips caught; FRAME, UNTRACKED and TABLE self-tests PASS; the fixture log round-trips (434), REPORT: no number moved, LABELS PASS (84); VERDICT NAMES PASS (172 names, 0 collisions, 4 cut names listed). 3b: 717 → 721, AndOr's 4. check_clean's score: 706 / (898 − 5) = 79.1% (v0+61: 80.3%; the rows checks add 70 mutants).
records/ci-expect-v0p57.json was rewritten in a clean checkout of this commit's files against this gate's log: CI EXPECT PASS, its self-test PASS.

## v0+62b · CI
Run 50816305940 on 0fca805 (message checked for skip markers before committing: none). Both jobs passed, on AMD EPYC 9V74 80-Core Processor and INTEL(R) XEON(R) PLATINUM 8573C. In each job's log: GATE: PASS; VERDICTS: PASS (434); KINDS12: PASS; **CLAIMS v0+62: PASS**, the claims run live on each machine; VERDICT NAMES: PASS (172 names, 0 collisions); CI EXPECT: PASS; MACHINES CHECK: PASS; UNRUN: PASS; WITNESS v0p62: held. Two other runs on b819799 passed after the pause: 50729163955 (the v0+61b push) and 50795562097 (the scheduled dot-gate run).
Harvests afterwards: unrun — 28 push heads since v0+54's calls, only the acknowledged ed9a65b without a run. Witness — v0p62 held, and the live compare matches (179 pushes). ci_watch PASS. MACHINES CHECK: PASS (7 CPU models reproduced, 0 disagreements, read 89 of 89 runs since the pin).
