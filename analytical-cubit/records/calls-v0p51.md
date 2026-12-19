# v0+51 calls · written before the runs

## Flags first
- **The frame breaks two uses on purpose.** Gate line 4ba and `--self-test-verdict` both hand `--verdicts` a fixture log. Under the frame that file is exactly the known-bad, so they move to a new, plainly named `--verdicts-lines` (compare only, no frame). Only the real gate log and CI's `/tmp/gate.log` go through `--verdicts`.
- **Exit codes split.** `--verdicts` exits 2 for "not a gate run" and 1 for "verdicts differ". Every self-test that expects a caught flip now requires exit **1** exactly. Otherwise a flipped verdict could "pass" by tripping the frame instead of the compare, which would be the v0+45 kind of vacuous pass.
- **The floor is derived, not typed.** Minimum non-empty lines = lines in records/verdicts.txt + gate-line headers declared in check.sh (now 293 + 113 = 406). The real v0+50 log has 626 and the fixture 289. A run prints a header per gate line on top of its verdicts; a summary prints only the verdicts.
- **known_bad_steps.py is excluded for cost.** One base run takes 380 s, so 47 mutants come to about 5 hours. The four picked (ci_watch, machines, mode_policy, kappa_sweep) total 350 mutants and about a minute.
- **Their base runs take 0.1 s.** That may mean the gate lines barely touch these scripts. The instruction trace counts what executed, so that will show.

## Calls · the frame
| # | call |
|---|---|
| F1 | the real v0+50 gate log passes `--verdicts`, exit 0 |
| F2 | the v0+50 fixture log fails `--verdicts`, exit 2, all three frame parts named |
| F3 | three known-bads made from the real log, each with exactly one frame part broken (first line dropped; last line made GATE: FAIL; verdict lines only, between the true first and last lines), each exit 2 naming only its own part |
| F4 | `--verdicts-lines` passes the fixture (the round trip still works) |
| F5 | the one-verdict flip on the fixture through `--verdicts-lines` exits 1 exactly; the S1 flip on the real log through `--verdicts` exits 1 exactly |

## Calls · four more scripts
| # | call |
|---|---|
| K1 | at least one of the four executes under 40% of its static instructions on its gate lines |
| K2 | first-run catch rate on code under test, all four pooled: between 50% and 85% |
| K3 | the first run finds at least one real gap (a survivor that can change a result and isn't caught) |
| K4 | every survivor left after fixes is backed by a measured check or a proof, as in v0+50 |

## Calls · Lean, the guarded pair
| # | call |
|---|---|
| L175 | `Guard.one_flip_fails`: from a state with the PASS word false and exit-ok false, flipping either one alone leaves the gate failing; by decide, no axioms |
| L176 | `Guard.both_flips_pass` (control): flipping both does pass, so the gate isn't simply constant |
| L177 | KnownBad52, "one flip is enough to fool the gate": 2 claims, both rejected by decide |

# Scores · appended after the runs (the calls above are not edited)

## The frame
| # | result | measured |
|---|---|---|
| F1 | **held** | the real v0+50 log: `--verdicts` exit 0, 293 identical |
| F2 | **held** | the fixture: exit 2, naming first line, last line, under the floor |
| F3 | **held** | first line dropped → exit 2 (first line) · last line GATE: FAIL → exit 2 (last line) · verdicts inside the true frame → exit 2 (under the floor) |
| F4 | **held** | `--verdicts-lines` passes the fixture |
| F5 | **held** | one-verdict flip through `--verdicts-lines`: exit 1; S1 flip on the real log through `--verdicts`: exit 1 |

**Amendment to the flags (the floor).** "Verdict lines + headers" overcounted. 293 verdicts ride on 289 lines, because an SV line can carry a pattern verdict too, so the floor I wrote down (406) was 4 too high. The synthetic control caught it: built from real headers and the real fixture, it fell under the floor and exited 2. The floor is now the fewest lines that carry every verdict (`fixture_lines()`, the same function `--fixture-log` writes) plus the headers: 289 + 113 = 402. The real log has 626 lines and the fixture 289. Tombstone 091.

## Four more scripts
| # | result | measured |
|---|---|---|
| K1 | **broke** | lowest executed share: ci_watch 239/528 = 45%, not under 40%. The 0.1 s base runs were cheap, not empty |
| K2 | **broke** | first run pooled 60/128 = 47%, under the 50% I called |
| K3 | **held** | four real gaps, one per script, all the same disease: a self-test or check that tests the verdict but not the fields behind it. ci_watch threw away its printed lines; machines compared 2 of 5 fields and never fed a one-pin log or a runner `##[` marker; mode_policy printed the record's k but judged with the live K, and its MODE POLICY line was unpinned; kappa_sweep printed stored flags and never recomputed them |
| K4 | **held** | after fixes 102/133 = 77%; 31 survivors, each backed by E10–E17 (`--kinds3`: 0 without a check; its known-bad, an uncovered survivor, fails) |

**machines was fixed twice.** Its after_fix row set is from after the second round (the `##[` fixture, the one-pin FAIL fixture, and naming the injected disagreement). first_run is the run before any fix.

**[nobody asked] My E15 reason was wrong before it was right.** I was going to write "CLEAN: FAIL is printed once per job". A passing CI job log has it five times, all from check_clean's own self-tests, after the real `CLEAN: PASS`. The reason holds only because the step runs under `bash -e` with the real check before its self-tests, so a failing job stops before they print. E15 now measures both conditions. Tombstone 092.

**[nobody asked] The sim bound is thin on this record.** E10's smallest margin to a flip is 1.14× for the sim bound (κ 3.5×, rec 3.68×). K = 9 still covers; K = 8 would flip a verdict.

## Lean
| # | result | measured |
|---|---|---|
| L175 | **held** | `Guard.one_flip_fails`, `Guard.one_flip_fails_all`: no axioms |
| L176 | **held** | `Guard.both_flips_pass` (control) and `Guard.pass_needs_both`: no axioms |
| L177 | **held** | KnownBad52: errors 2, by-decide 2 |

E17 uses the theorem's shape on a live script. With a second fault planted in machines (it counts the disagreement but no longer names it), each `and → or` flip alone still shows the gate a failure; both flips together fool it (a planted false reason in the self-test).

**[nobody asked] The record keeps one executed count per script.** `build_kinds3` writes `executed`/`static` on every build, so the after_fix build overwrote the first run's. K1 was scored on the first run (ci_watch 239/528 = 45%, from that run's printed line); the record now shows 247/536 = 46% because the fixes added self-test code. The page says both.

## GATE
First run: GATE: PASS. The verdict diff showed `SV SELF-TEST (one injected disagreement) :: PASS caught` gone with nothing replacing it: my new label had a comma, and the SV parser's label rule allows none (nor semicolons), so the check silently dropped out of the verdict record (093). The KINDS3 self-test label had the same problem with semicolons. Both relabelled, gate run again (/tmp/gate_v51b.txt).

**[nobody asked] 47 indented lines in the gate log say PASS but no verdict rule tracks them** (45 before this turn). Each is guarded by its own gate line's pins or exit code, so nothing is unchecked, but the verdict compare can't see them.
Second run: GATE: PASS, 646 lines. Verdict diff, counted as a multiset: +8 −3, all reviewed (the 4ba line now `VERDICT LINES`; the equiv self-test with six planted reasons; E13; the frame self-test, whose `FAIL` is the text "GATE: FAIL" naming a known-bad; KINDS3 ×3; machines' relabelled check back in the record). Record 293 → 298. My first rewrite used a set and dropped duplicates (270); `--verdicts` failed at once, and the file was restored and rewritten as a multiset (094). Then on the real log: VERDICTS PASS (298), S1 flip and one-verdict flip both caught (exit 1), FRAME SELF-TEST PASS with the real log as control, round trip through a scratch path. Whole-log diff against v0+50: 36 changed lines, every one this turn's. 3b: 659 → 663, the four Guard theorems, no generated ones.

## v0+51b · CI
Run 50539014932 on 8377d83: gate (A) on Intel Xeon 6975P-C and gate (B) on AMD EPYC 7763, both success. In each job's log: GATE: PASS, VERDICTS: PASS (298), EQUIV CHECK: PASS (19 of 19 reasons hold), KINDS3: PASS, and the new CI step's **FRAME SELF-TEST on the real log gate.log: PASS**, so the frame's control is now a real CI run. The "GATE: FAIL" text in those logs is the frame self-test naming its known-bad, inside a PASS line. ci_watch: PASS. machines: 7 CPU models, 0 disagreements; --check PASS.

**[nobody asked] "120 jobs since the pin" is a window, not a total.** machines.py asks GitHub for `--limit 60` runs. CI has run 65 times since the pin (78d2a71), so the harvest reads the newest 60 and the 5 oldest drop out of the record without a word. The count has stood at 120 for two turns because it is capped: 60 runs × 2 jobs.
