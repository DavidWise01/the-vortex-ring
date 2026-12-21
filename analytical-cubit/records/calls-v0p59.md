# v0+59 calls · committed alone and pushed alone, before any run

## Flags first
- **The "missing" half reads the record, and the record must not change to test it.** The 6 long lines can't go into records/untracked-verdicts.txt, or the real gate would fail. So the child will take its list of named lines from a file named by `CC_NAMED`, which only the untracked self-test sets, to a temp file holding the record's 3 lines plus 6 planted ones of 130 characters. This is a new way in. The child honours it only for a file under the temp directory. The real gate never sets it, and a known-bad checks that a non-temp path is ignored.
- **"Second fixture" may not be what these 7 need.** All 7 survivors still trip, but the *amount* they trip by moved: a row planted twice, a row added without removing the one it replaced, seven long lines turned into six or eight, the wrong case run twice. What's missing is a check on **how much changed**, not another input. I'll make CC_DETAIL print the rows that left and arrived. Then each self-test checks that exactly its planted rows moved (−1 +1 for one flip, −6 +6 for six, and so on). If one of the 7 still survives after that, it gets a second fixture and its name in the record.
- **Line numbers move again,** so check_clean's mutation record, the CI replay and the fixture measurement are all rerun on the new source.

## Calls
| # | call |
|---|---|
| R1 | with 6 long named lines missing, all 8 survivors on the two "missing" slices (check_clean 263 and its copy in child_expect: 5 → 4, 5 → 6, 120 → 119, 120 → 121, ×2) are caught by the gate |
| R2 | known-bad: a copy of check_clean whose "missing" list slices at 4 fails the untracked self-test; the unchanged copy passes |
| R3 | known-bad: with `CC_NAMED` pointing at a file outside the temp directory, the child reads the record anyway |
| W1 | after each self-test checks the rows its plant moved, all 7 v0+58 "still trips" survivors are caught by the gate; 0 left to name |
| W2 | known-bad: a fixture edit that flips six other rows (the same count, shifted by one) shows as **different** under the new CC_DETAIL and as **same** under v0+58's |
| W3 | the new own-fixture survivors of check_clean, measured again: 0 trip differently |
| K1 | check_clean's after-fix mutation run finishes in under 20 minutes, on the first try |
| L199 | `Refine.finer_sees`: if obs₁ = f ∘ obs₂ and some test of obs₁ separates p and q at x, some test of obs₂ does too; no axioms |
| L200 | control: the reverse fails. The full output separates progA and progB at 3, and no test of the verdict does |
| L201 | KnownBad60, "a coarser observation catches something the finer one misses": 2 claims, both rejected by decide |

# Scores · appended after the runs (the calls above were committed alone as 9066d90 and pushed alone; GitHub's log: 2026-12-20T22:42:51Z)
| # | result | measured |
|---|---|---|
| R1 | **held** (8 of 8) | the untracked self-test plants a named list (the record's 3 lines + 6 of 130 characters) in a .named temp file and points the child at it through CC_NAMED. All 8 survivors on the two "missing" slices (5 → 4, 5 → 6, 120 → 119, 120 → 121, in the child and in child_expect) are caught, and so are the 8 on the "new" halves of the same lines |
| R2 | **held** | tests/reach_v0p59.py: a copy slicing the missing list at 4, and one cutting its lines at 119, each fail the untracked self-test; the unchanged copy passes |
| R3 | **held** | a copy that honours CC_NAMED from any path fails it too. The fence itself changed on the way. The calls said "under the temp directory"; the first mutation run stopped at its base because the harness's own copy of the tree lives under /tmp. It is now a .named file directly in the temp directory (112) |
| W1 | **held** (7 of 7) | each self-test case now checks the rows its plant moved: (left, arrived, new, missing). All 7 of v0+58's "still trips" mutants are caught: i − 1, i + 2, i + 0 in the table flip, range(6) and range(8) for the long lines, cases[2] for cases[3], and two flips for one. 0 left to name |
| W2 | **held** | tests/fixture_trips_v0p59.py --self-test: six other rows flipped (rows16[1:7]): the self-test still passes; v0+59's detail calls it **different**, v0+58's **same**; the unmutated one is the same as itself |
| W3 | **broke** | the first measurement of the new survivors found 3 tripping differently. Two removed a different named line (named[-2], named[0]) and still moved exactly (0, 0, 0, 1): a count says how many, not which (113). The third read argv twice in the table self-test and tested the synthetic log while naming the real one. Fixed: the untracked cases now check which line moved, and the table reads argv once. A fourth case (a row flipped and a line planted) kills rows_moved's `and → or`. Final measurement: 70 of 70 trip exactly as the original |
| K1 | **broke** | not on the first try. The first run stopped at its base (112). The next three took 1072 s, 1065 s and 1104 s, each under 20 minutes; two were superseded by the fixes above |
| L199 | **held** | `Refine.finer_sees`: no axioms |
| L200 | **held** | `Refine.coarser_misses`: the full output separates progA and progB at 3, and no test of the verdict does; no axioms |
| L201 | **held** | KnownBad60: errors 2, by-decide 2 (gate line 2bh) |

**[nobody asked]** One run_child mutant (line 320, `and → or`, the same line as v0+58's 290) reaches no gate line's output. tests/targeted_v0p59.py kills it once, with the propagation known-bad, in a copy. v0+58's harmless-edit known-bad named its edit by the planted line's text, which the new table case also plants, so the edit now names the untracked case by its context. The REACH SELF-TEST's verdict line is cut at the first ": " inside its parenthesis ("the missing half"). It is still tracked and pinned, but the name is short.

## GATE
GATE: PASS, 813 lines. Verdicts, as a multiset: +9 −4, each reviewed. Added: CALLS ORDER v0p59, WITNESS v0p59, MARKER 9066d90, REACH SELF-TEST, FIXTURE TRIPS v0+59 SELF-TEST, KINDS9 with its self-test and check_clean row, and the verdict self-test under its new words. Removed: the three KINDS8 rows (carried to KINDS9) and the old words. Record 412 → 417. Untracked: 3, all named. On the real log: VERDICTS PASS; both flips caught; FRAME, UNTRACKED and TABLE self-tests PASS; the fixture log round-trips (417), REPORT: no number moved, LABELS PASS (84). Whole-log diff against v0+58: every difference is this turn's. 3b: 709 → 711, Refine's 2. check_clean's score: 560 / (694 − 5) = 81.3% (v0+58: 71.0%).
records/ci-expect-v0p57.json was rewritten in a clean checkout of this commit's files against this gate's log: CI EXPECT PASS, its self-test PASS.

## v0+59b · CI
Run 50699673433 on 4fe165f (message checked for skip markers before committing: none). Both jobs passed, on AMD EPYC 7763 64-Core Processor and AMD EPYC 9V45 96-Core Processor. In each job's log: GATE: PASS; VERDICTS: PASS (417); KINDS9: PASS; MACHINES CHECK: PASS; UNRUN: PASS; WITNESS v0p59: held; **CI EXPECT: PASS**, all 15 check_clean commands' exit codes and printed lines matching the clean-checkout record, the untracked self-test's six missing named lines and the outside-the-temp-dir list included; **CI EXPECT SELF-TEST: PASS**. The v0+58b records commit's own run (50689271184 on 835568e) also passed.
Harvests afterwards: unrun — 19 push heads since v0+54's calls, only the acknowledged ed9a65b without a run. Witness — v0p59 held, and the live compare matches (170 pushes). ci_watch PASS. MACHINES CHECK: PASS (7 CPU models reproduced, 0 disagreements, read 82 of 82 runs since the pin).
