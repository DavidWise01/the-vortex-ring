# v0+63 calls · committed alone and pushed alone, before any run

## Flags first
- **Where the stricter rule bites.** v0+62's rule was "a slot lands on nothing if NO mode notices it". The stricter rule judges every (mode, slot) pair on its own, for every run that mode has: a pair passes only if that mode notices that slot on that run. Pairs for runs a mode doesn't have (k beyond its run count) aren't pairs, so they're not counted. v0+62 had 112 such pairs, and 12 failed this rule.
- **What "no verdict rows moved" reads.** For untracked runs 1–4 the check is that the rows that left and the rows that arrived are both empty: the plant touches only untracked lines. For the table's run 5 (the last row flipped), the check is the same pairing the other table runs use: the rows that arrived are exactly the rows that left with PASS made FAIL, and no untracked line moved. Neither reads the variable that made the plant (graveyard 116).
- **The known-bad for the rule is v0+62's own source.** "Last turn's 12 pairs must fail the stricter rule" is checked by running the strict matrix on check_clean as committed in 0fca805, from git. It must report exactly those 12.
- **The Lean model of a family.** A fault family is a list of the (part a, part b) values each fault produces. "Changes two parts together" means every fault gives a = b. By AndOr.agree_iff, `a && b` and `a || b` then agree on every member, so nothing in the family tells them apart.

## Calls
| # | call |
|---|---|
| B1 | after the fix, the strict matrix has every (mode, slot) pair noticed in its own mode: 0 unseen of 112 |
| B2 | known-bad: an untracked self-test whose run 2 ignores the verdict rows leaves `left@2` unseen in untracked |
| B3 | the 12 pairs v0+62 named are all noticed now, each in its own mode |
| S1 | known-bad: the strict rule, run on check_clean as committed in 0fca805, reports exactly 12 unseen pairs and fails |
| S2 | the strict rule is the one the gate enforces: `conjuncts_v0p63.py --print` exits 1 on any unseen pair, and KINDS13 reads it |
| S3 | KINDS13 open 0; no logic survivor without a killing fault or a claim that holds |
| K1 | check_clean's mutation run finishes in under 35 minutes, on the first try |
| L211 | `Family.blind`: if every fault in a family gives equal parts, `a && b = a ‖ b` on every member; no axioms beyond those AndOr uses (none) |
| L212 | control: `Family.one_part_sees`: a family holding one fault with unequal parts has a member where they differ (by decide) |
| L213 | KnownBad64, "a fault that breaks both parts tells and from or": 2 claims, both rejected by decide |

# Scores · appended after the runs (the calls above were committed alone as a07e103 and pushed alone; GitHub's log: 2026-12-21T16:02:53Z)
| # | result | measured |
|---|---|---|
| B1 | **held** | the strict matrix: 112 (mode, slot) pairs, k only up to each mode's runs, each fault run alone and compared by exit and printed output against no fault, each judged in its own mode: 0 unseen |
| B2 | **held** | an untracked self-test whose run 2 ignores the verdict rows leaves `left@2` unseen in untracked; unchanged, untracked has 0 unseen |
| B3 | **held** (12 of 12) | every pair v0+62 named is noticed now in its own mode: arrived@1–4, left@1–4 and new@4 in untracked, arrived@5, missing@5 and new@5 in the table |
| S1 | **held** | check_clean as committed in 0fca805, from git, under the strict rule: exactly 12 unseen pairs (table and untracked), and the rule fails it |
| S2 | **held** | `conjuncts_v0p63.py --print` exits 1 on any unseen pair; KINDS13 reads `slots_nothing`, and its self-test plants one unseen pair and sees KINDS13 fail |
| S3 | **held** | KINDS13: 42 logic survivors, 29 killed by a one-part fault (21 by exit, 8 by output), 13 backed by a claim that holds, 0 unbacked, open 0 |
| K1 | **held** | 916 mutants in 1756 s, under 35 minutes, on the first try |
| L211 | **held** | `Family.blind`: no axioms. The first proof (cases and simp_all) used propext and Quot.sound, so it now goes through AndOr.agree_iff |
| L212 | **held** | `Family.one_part_sees` (by decide): no axioms |
| L213 | **held** | KnownBad64: errors 2, by-decide 2 (gate line 2bl) |

**[nobody asked]** The first edit for untracked runs 1–3 put its comment where the line's last statement was, so `moved_ok += counts == mv and right` became part of the comment. The self-test still printed PASS, beside "rows moved as planted: 4 of 7". Gate line 4bk caught it, run alone before the mutation pass, because it pins the whole printed line (120). check_clean's adjusted score fell from 79.1% to 78.5%, because the new checks bring 18 mutants of their own and 9 more are caught. Of v0+62's 123 own-fixture survivors, 17 are caught by the gate now.

## GATE
GATE: PASS, 868 lines, on the first run. Verdicts, as a multiset: +9 −3, each reviewed. Added: CALLS ORDER v0p63, WITNESS v0p63, MARKER a07e103, CLAIMS v0+63, the CONJUNCTS v0+63 self-test, the follow line, KINDS13 with its self-test and check_clean row. Removed: the three KINDS12 rows (carried to KINDS13). Record 434 → 440. Untracked: 3, all named. On the real log: VERDICTS PASS; both flips caught; FRAME, UNTRACKED and TABLE self-tests PASS; the fixture log round-trips (440), REPORT: no number moved, LABELS PASS (84); VERDICT NAMES PASS (178 names, 0 collisions, 4 cut names listed). 3b: 721 → 723, Family's 2. check_clean's score: 715 / (916 − 5) = 78.5%.
records/ci-expect-v0p57.json was rewritten in a clean checkout of this commit's files against this gate's log: CI EXPECT PASS, its self-test PASS.

## v0+63b · CI
Run 50856475649 on 78b6d74 (message checked for skip markers before committing: none). Both jobs passed, on AMD EPYC 9V45 96-Core Processor and AMD EPYC 9V74 80-Core Processor. In each job's log: GATE: PASS; VERDICTS: PASS (440); KINDS13: PASS; CLAIMS v0+63: PASS; VERDICT NAMES: PASS (178 names, 0 collisions); CI EXPECT: PASS; MACHINES CHECK: PASS; UNRUN: PASS; WITNESS v0p63: held. The v0+62b records commit's own run (50821414759 on 898869f) had passed too.
Harvests afterwards: unrun — 31 push heads since v0+54's calls, only the acknowledged ed9a65b without a run. Witness — v0p63 held, and the live compare matches (182 pushes). ci_watch PASS. MACHINES CHECK: PASS (7 CPU models reproduced, 0 disagreements, read 91 of 91 runs since the pin).
