# v0+58 calls · committed alone and pushed alone, before any run

## Flags first
- **The 22 failure-text survivors are on four lines** (check_clean 248, 255, 260, 261), the diagnostics `--verdicts-lines` and `--verdicts` print when they fail. Some of the 22 can't be killed with today's records. Two of them, for example, slice the "missing" list at 5 lines and 120 characters, but records/untracked-verdicts.txt names only 3 lines, each short. Those stay data-equivalent, named.
- **"Show the planted failure still trips" needs something to compare.** A self-test that passes has already checked that its plant trips. The question is whether it trips the *same way* with the changed fixture. I'll add an opt-in detail channel (`CC_DETAIL=1`) that prints what each plant observed. The normal output doesn't change. A measurement compares the mutant's detail with the original's. "Same" backs a survivor; "different but still passing" means the test is too weak and gets a second fixture.
- **Source edits move line numbers,** so check_clean's mutation record and the CI replay are rerun on the new source.

## Calls
| # | call |
|---|---|
| P1 | after the self-tests compare their children's printed failure text, at least 15 of the 22 failure-text survivors are caught by the gate |
| P2 | known-bad: changing one failure message on each of the four lines (248, 255, 260, 261) makes the self-test that reads it fail, 4 of 4 |
| F1 | of the 63 own-fixture survivors still surviving, every one observes the same failure as the original under `CC_DETAIL=1`; none trips differently |
| F2 | known-bad: three fixture edits that make a plant harmless (the shorter test's x 1.0 → 1.5 plant turned into 1.0 → 1.0; a class's outside move turned into its inside move; the untracked plant's PASS turned into "pass") each make their self-test fail, 3 of 3 |
| K1 | check_clean's after-fix run finishes in under 20 minutes |
| L196 | `Observe.indistinguishable`: if obs ∘ p = obs ∘ q, every test t : γ → Bool of the observation gives the same answer for p and q; no Mathlib, no axioms beyond propext |
| L197 | control: an observation of (verdict, message) tells two programs apart that the verdict alone can't (by decide) |
| L198 | KnownBad59, "a check that reads only the verdict line sees every changed failure message": 2 claims, both rejected by decide |

# Scores · appended after the runs (the calls above were committed alone as 09449f1 and pushed alone; GitHub's log: 2026-12-20T21:13:02Z)
| # | result | measured |
|---|---|---|
| P1 | **held** (18 of 22) | the verdict, table and untracked self-tests now run their child through `run_child`, which compares its printed lines with `child_expect`, an independent copy of what `--verdicts` and `--verdicts-lines` must print. 18 of the 22 failure-text survivors are caught. The 4 left are on the "missing" half (R8): it lists at most 5 lines of 120 characters, and the record names 3 short lines, so its slice is never reached |
| P2 | **held** (4 of 4) | tests/propagate_v0p58.py changes one word in each of the four failure messages, in a copy; each makes the self-test that reads it fail, and the unchanged copy passes all four |
| F1 | **broke** | there were 79 own-fixture survivors, not 63: the new fixtures add mutants of their own. Under `CC_DETAIL=1`, 72 observe exactly what the original observes; 7 still trip, with every case's exit code and expected output, but on another row or at another size. None became harmless. The 7 are backed as "still trips", named in records/fixture-trips-v0p58.json (110) |
| F2 | **held** (3 of 3) | the x 1.0 → 1.5 plant made 1.0 → 1.0, a class's outside move made its inside move, and the untracked PASS made "pass": each self-test fails; the control passes |
| K1 | **held** | check_clean's after-fix run: 847 s. An earlier run of 818 s was wasted: its base failed three gate lines whose pins I hadn't updated, so every mutant looked caught. The harness now stops when its base fails (109) |
| L196 | **held** | `Observe.indistinguishable` (by `rw [h x]`): no axioms |
| L197 | **held** | `Observe.verdict_blind` (progA and progB give the same verdict everywhere) and `Observe.message_sees` (their messages differ at 3, by decide): no axioms |
| L198 | **held** | KnownBad59: errors 2, by-decide 2 (gate line 2bg) |

**[nobody asked]** Matching survivors across records by (line, change, kind) put two different mutants on line 303 under one key; they are now matched by position (111). The fixture measurement and its known-bad wrote the same copy's name at once; each process now names its own copy. One mutant in run_child (line 290, `and → or`) reaches no gate line's output: tests/targeted_v0p58.py kills it with the propagation known-bad, once, in a copy.

## GATE
GATE: PASS, 800 lines. Verdicts, as a multiset: +10 −3, each reviewed. Added: CALLS ORDER v0p58, WITNESS v0p58, MARKER 09449f1, PROPAGATE SELF-TEST, FIXTURE TRIPS SELF-TEST, KINDS8 with its self-test and check_clean row, and the verdict and table self-tests under their new words. Removed: KINDS7 check_clean (moved to KINDS8) and the old words of those two self-tests. Record 405 → 412. Untracked: 3, all named. On the real log: VERDICTS PASS; both flips caught; FRAME, UNTRACKED and TABLE self-tests PASS; the fixture log round-trips (412 lines), REPORT: no number moved, LABELS PASS (84). Whole-log diff against v0+57: every difference is this turn's, plus the gate machine's clock speed (2.10 → 2.30 GHz) in three kernel lines, whose numbers didn't change. 3b: 706 → 709, Observe's 3.

## v0+58b · CI
Run 50686424790 on 87ee7ad (message checked for skip markers before committing: none). gate (A) on AMD EPYC 9V74 80-Core Processor and gate (B) on INTEL(R) XEON(R) PLATINUM 8573C both passed. In each job's log: GATE: PASS; VERDICTS: PASS (412); KINDS8: PASS; MACHINES CHECK: PASS; UNRUN: PASS; WITNESS v0p58: held; **CI EXPECT: PASS**, all 15 check_clean commands' exit codes and printed lines matching the record written in the clean checkout, the self-tests' new words included; **CI EXPECT SELF-TEST: PASS**.
Harvests afterwards: unrun — 16 push heads since v0+54's calls, only the acknowledged ed9a65b without a run. Witness — v0p58 held, and the live compare matches (167 pushes). ci_watch PASS. MACHINES CHECK: PASS (7 CPU models reproduced, 0 disagreements, read 80 of 80 runs since the pin).
