# v0+57 calls · committed alone and pushed alone, before any run

## Flags first
- **Some "stubborn" survivors can't be killed by data through today's gate.** jump_sim's E23 survivors and kappa_sweep's E11/E12 live in modes the gate never calls, such as a second argument or `--build`. Adding an input to a self-test won't reach them. Killing them means the gate calls the mode, or the mode's logic moves into a function the self-test calls. I'll do whichever is cheaper, line by line, and say which.
- **"CI reads output" means a pinned expectation per command, not eyeballing.** The CI step will run each check_clean command and compare its printed lines with a record. Two kinds of text can't be pinned exactly: the log's file name and the machine's own CPU. Both are normalised by rule, and the rule is printed.
- **machines' v0+54 mutation outcomes predate line 11's new text (106).** I'm not rerunning them this turn.

## Calls
| # | call |
|---|---|
| C1 | all 6 of check_clean's named open gaps are caught by the gate after fixes (records/open-gaps-v0p57.json empty) |
| C2 | with CI comparing printed output as well as exit codes, the CI replay catches at least 10 more of check_clean's gate survivors than exit codes alone |
| C3 | known-bad: a copy of check_clean with one word changed in one printed message passes every exit-code check and fails the output check |
| J1 | jump_sim: at least 15 of its 31 survivors are caught after new inputs |
| J2 | kappa_sweep: at least 10 of its 21 survivors are caught after new inputs |
| J3 | known-bad: every survivor whose killing input was added to a self-test shows CAUGHT on the rerun; none that I targeted stays SILENT |
| K1 | jump_sim's and kappa_sweep's after-fix mutation runs each finish in under 10 minutes |
| L193 | `Split.first_piece`: for n ≥ 1, the first piece of a list split at most n times at a separator equals the first piece at n = 1; no Mathlib, propext and Quot.sound at most |
| L194 | control: at n = 0 the first piece can differ (a concrete case, by decide) |
| L195 | KnownBad58, "maxsplit 2 changes the first piece": 2 concrete claims, both rejected by decide |

# Scores · appended after the runs (the calls above were committed alone as 1e77db9 and pushed alone; GitHub's log: 2026-12-20T17:23:09Z)
| # | result | measured |
|---|---|---|
| C1 | **broke** (4 of 6) | four open gaps are caught by four units in the gate's untracked self-test (a log not ending in a GATE line keeps its last line; an empty log; a fixture line's three spaces; only the first " :: " replaced). The other two can never be caught: EQ-cpu (the whole match adds only spaces and a terminator, none of which can hold "cpu=") and EQ-tb (every TB row starts "TB ", so w[2] is a space split() drops). records/open-gaps-v0p57.json is empty (108) |
| C2 | **broke** | the CI replay of check_clean's 146 gate survivors through CI's 15 commands: 40 caught by exit code, 40 by exit code or printed output. +0. The self-tests print one verdict each; the failure text a mutant changes stays in their child processes (107) |
| C3 | **held** | a copy of check_clean with "moved" changed to "changed" in one message: all 15 exit codes unchanged; tests/ci_expect_v0p57.py names exactly one command (--report, line 1); the unchanged copy differs on 0 |
| J1 | **held** | jump_sim 49/80 → 69/80: 20 more caught. 19 aimed inputs: a deciding move exactly at half the top, one float under it, a rise of exactly 20×, a negative previous move, and a need on and just past each rung of the ladder |
| J2 | **held** | kappa_sweep 20/41 → 31/41: 11 more caught. The old edge used K itself, so a changed K moved both sides; the new edges write 10, ε and the bound formulas out, at the bound and one float past it, plus an empty operand list |
| J3 | **held** | 0 survivors left on aimed lines (KINDS7). Four survivors on those lines are equivalent (EQ-cross): at i = 0, prev is 0 and m > 0 already decide; m ≥ top/2 with top ≠ 0 forces m > 0 |
| K1 | **broke** | jump_sim's after-fix run took 842 s, over the 10 minutes I called; kappa_sweep's 25 s |
| L193 | **held** | `Split.first_piece` and `Split.first_piece_any`: propext only |
| L194 | **held** | `Split.zero_differs` (maxsplit 0 keeps 'a;b' whole) and `Split.it_cuts` (the split really cuts): no axioms |
| L195 | **held** | KnownBad58: errors 2, by-decide 2 (gate line 2bf) |

**[nobody asked]** equiv_check paired kappa_sweep and jump_sim with records their new source no longer matched. Both now read the v0+57 record, and E10 backs 0 mutants: every one it backed is now caught. score.py's known-bad had planted a tag on E10, which v0+57 kills, so it now plants on drift_screen's E4 (EPS one float up, with a drift exactly at the mutant's bound: calibrated k 10 vs 1). Its detail no longer prints "CLEAN: FAIL" (106), so its verdict words are "PASS", not "PASS FAIL FAIL". Gate line 4bn failed in my first single-line run because I repinned before harvesting the push log.

## GATE
GATE: PASS, 786 lines. Verdicts, as a multiset: +10 −2, each reviewed. Added: CALLS ORDER v0p57, WITNESS v0p57, MARKER 1e77db9, CI EXPECT COVER, KINDS7 ×5, and the SCORE SELF-TEST under its new words. Removed: KINDS6 check_clean (moved to KINDS7) and the old SCORE SELF-TEST words. Record 397 → 405. Untracked: 3, all named. On the real log: VERDICTS PASS; both flips caught; FRAME, UNTRACKED and TABLE self-tests PASS. Whole-log diff against v0+56: every difference is this turn's. 3b: 695 → 706, all 11 new constants in Split: my 4, 3 equation lemmas for splitN, 4 private match equations.
records/ci-expect-v0p57.json was written in a clean checkout of this commit's files, against this gate's log. There, CI EXPECT is PASS and its self-test is PASS, and every command exits 0.

## v0+57b · CI
Run 50663356765 on 8e70c8c (message checked for skip markers before committing: none). gate (A) on INTEL(R) XEON(R) PLATINUM 8573C and gate (B) on Intel(R) Xeon(R) 6975P-C both passed. In each job's log: GATE: PASS; VERDICTS: PASS (405); KINDS7: PASS; MACHINES CHECK: PASS; UNRUN: PASS; WITNESS v0p57: held. The new step also passed in each job: **CI EXPECT: PASS**, with all 15 check_clean commands' exit codes and printed lines matching the record written in the clean checkout, and **CI EXPECT SELF-TEST: PASS**, the one changed word caught with every exit code unchanged.
Harvests afterwards: unrun — 13 push heads since v0+54's calls, only the acknowledged ed9a65b without a run. Witness — v0p57 held, and the live compare matches (164 pushes). ci_watch PASS. MACHINES CHECK: PASS (7 CPU models reproduced, 0 disagreements, read 78 of 78 runs since the pin).
