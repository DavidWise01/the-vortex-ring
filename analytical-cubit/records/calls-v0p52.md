# v0+52 calls

## Flags first
- **These calls were written late.** I measured recommendations 1 and 2 (the widened label rule; the machines harvest at --limit 60 and in full) before writing this file. Their rows below are therefore **records, not calls**, and are marked so. Only the Lean calls and the gate calls (G1–G3) were written before their runs. (Tombstone 095.)
- **I went past the ask on rec 1.** Commas and semicolons alone still left 10 self-test labels untracked (they hold %, ≥, ×, *, δ, κ). A label is now anything up to its colon. On the v0+51 log that changes **0** existing SV lines (the match is lazy, so a line that matched before stops at the same colon), tracks **27** more, and leaves **27** untracked: the 25 rows of 4ai's 1x/16x table and two lines that start lowercase (`rec2`, `instrument`). Those 27 are named in `records/untracked-verdicts.txt`.
- **A third exit code.** `--verdicts`: 2 = not a gate run (frame), 1 = verdicts differ, 3 = an untracked PASS line that isn't named, or a named one that's gone. Checked in that order.
- **machines.py changed after its v0+51 mutation record.** That record describes v0+51's source. The window code is not mutation-tested; its known-bads are in `--self-test-window`.

## Records (measured before this file existed)
| # | what was measured |
|---|---|
| R1 | the wide rule on the v0+51 log: 0 existing SV lines changed, 27 newly tracked, 27 still untracked (25 table rows + 2 lowercase lines) |
| R2 | `--self-test-untracked` on the synthetic log: control exit 0; a planted lowercase PASS line exit 3; a named line removed exit 3 |
| R3 | `machines.py --limit 60`: FAIL, the listing never reached back past the pin, nothing written (record md5 unchanged) |
| R4 | `machines.py` in full: read 66 of 66 runs since the pin, 130 jobs, 7 CPU models, 0 disagreements; the old record failed `--check` (no window), the new one passes |
| R5 | `--self-test-window`: a listing cut at 2 of 3 is not a full window; a record whose window missed the pin fails `--check` |

## Calls · written before the run
| # | call |
|---|---|
| L178 | `MCDC.word_matters`, `MCDC.exit_matters`: from (true, true), flipping either one alone changes the gate; by decide, no axioms |
| L179 | `MCDC.and_or_agree_at_TT` and `MCDC.and_or_differ_at_TF`: `and` and `or` give the same answer at (true, true) and different answers at (true, false) — why a passing run alone can't kill an `and → or` mutant |
| L180 | KnownBad53, 2 claims, both rejected by decide: "flipping the exit alone from (true, true) still passes"; "`and` and `or` differ at (true, true)" |
| G1 | the v0+52 gate log has **more** untracked PASS lines than 27, because this turn adds lines; each new one starts with a capital and so is tracked — call: the untracked count stays exactly 27 |
| G2 | the verdict record grows by at least 27 (the newly tracked lines) |
| G3 | CI runs `--self-test-untracked` on its real log and it passes on both jobs |

# Scores · appended after the runs
| # | result | measured |
|---|---|---|
| L178 | **held** | `MCDC.word_matters`, `MCDC.exit_matters`, `MCDC.each_condition_independent`: no axioms |
| L179 | **held** | `MCDC.and_or_agree_at_TT`, `MCDC.and_or_differ_at_TF`: no axioms |
| L180 | **held** | KnownBad53: errors 2, by-decide 2 (gate line 2ba) |
| G1 | **broke** | the v0+52 log has **28** untracked PASS lines, not 27. The 28th is my own new gate-line header, "4bk every PASS line tracked or named…": a description, not a verdict, but it says PASS. The new check caught it on its first real run. Named in the list rather than reworded, because that is the path the check is built for, and it spared a third gate (096) |
| G2 | **held** | the record grew 298 → 327: the 27 newly tracked lines plus the two new self-tests (UNTRACKED, WINDOW); nothing removed |
| G3 | pending | CI |

## GATE
GATE: PASS, 650 lines. Verdicts, as a multiset: +29, −0, each reviewed. Some of the newly tracked parses are odd but deterministic: `SILENT   jump_sim.py :: CAUGHT` is a table row whose first word is an outcome; `M5 SCORED DEAD  KNOWN-BAD … :: SILENT` reads a pattern verdict's tail. On the real log: VERDICTS PASS (327 identical, 28 untracked each named), S1 flip and one-verdict flip caught (exit 1), FRAME SELF-TEST and UNTRACKED SELF-TEST both PASS with the real log as control, round trip through a scratch path. Whole-log diff against v0+51: every difference is this turn's. 3b: 663 → 668, the five MCDC theorems.

## v0+52b · CI
Run 50549761652 on 7e9fb75: gate (A) on Intel Xeon Platinum 8573C and gate (B) on AMD EPYC 9V45, both success. In each job's log: GATE: PASS; VERDICTS: PASS (327 identical; 28 untracked PASS lines, each named); FRAME SELF-TEST and **UNTRACKED SELF-TEST on the real log gate.log: PASS**. **G3 held.** MACHINES CHECK in CI: read 66 of 66 runs since the pin. Harvested afterwards here: see the line below.
Harvest after CI: MACHINES CHECK: PASS (7 CPU models reproduced, 0 disagreements, read 67 of 67 runs since the pin)
