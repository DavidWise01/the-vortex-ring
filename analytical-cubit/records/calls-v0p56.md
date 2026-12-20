# v0+56 calls · committed alone and pushed alone, before any run

## Flags first
- **Tags go on survivors, not on reasons.** Several reasons cover both kinds. E15 backs machines' two `maxsplit 1 → 2` mutants on line 14: the `##[` split keeps its `[0]` for every string (equivalent), the `CLEAN: FAIL` split's `[1]` changes when the text appears twice (data). E22 backs blind_sweep's centring (equivalent) and RS, which `--build` would change (not equivalent).
- **"Equivalent" is read strictly: no input in any mode can kill it.** A mutant that only `--build`, a second argument, or another record could expose is *data-equivalent* here. Mode counts as data.
- **E6 is data-equivalent, and its Lean proof covered less than the code needs.** variant_verdict's `max(…, 0)` sits inside a `min` over every other variant, in the branch where not all are in band. One in-band variant there makes the floor bind. Floor's theorem was stated for out-of-band values only.
- **Scores:** per script, from each script's latest mutation record. A killed mutant is CAUGHT; VISIBLE and SILENT are survivors. Score = killed ÷ (total − equivalent). machines appears in two records; v0+54's counts.
- **check_clean.py is named by most gate lines added since v0+46**, so its base run may be long. I'll measure before running it, and sample it too if a full run costs more than an hour.
- **known_bad_steps.py: a random sample of 10 of its mutants, seed 56.** That is a sample, so its rate comes with a 95% Wilson interval.

## Calls
| # | call |
|---|---|
| S1 | fewer than 1 in 10 of all survivors across the records is truly equivalent |
| S2 | a constructed input (an in-band and an out-of-band variant together) kills variant_verdict's floor mutant |
| S3 | known-bad: three data-equivalent survivors deliberately tagged equivalent (E1's float edge, E6's floor, machines' `CLEAN: FAIL` split) are each refuted by a constructed input |
| S4 | removing the equivalents from the denominators raises no script's score by more than 6 points |
| K1 | check_clean.py's gate lines take over 20 s per base run; kernel_spreads and kernel_variants each finish their full first run in under 5 minutes |
| K2 | of known_bad_steps' 10 sampled mutants, at least 5 that land in code under test are caught |
| L190 | `Centring.numerator_indep`: over integer pairs, if Σ(aᵢ − m) = 0 then Σ(aᵢ − m)(bᵢ − c) is the same for every c; by induction, no Mathlib, propext and Quot.sound at most |
| L191 | control: without Σ(aᵢ − m) = 0, the numerator does depend on c (a concrete case by decide) |
| L192 | KnownBad57, "the centring constant c changes the numerator": 2 concrete claims, both rejected by decide |

# Scores · appended after the runs (the calls above were committed alone as 5950037 and pushed alone; GitHub's log: 2026-12-20T12:36:43Z)
| # | result | measured |
|---|---|---|
| S1 | **held** | 13 of 306 survivors are truly equivalent (4.2%), each with a kill attempt that failed (`score.py --equiv`) |
| S2 | **broke** | no input kills variant_verdict's floor mutant. The `min` runs only over out-of-band variants (`if not (s1/10 <= o <= s1*10)`), where the distance is already positive. 40,000 random and edge-value cases (±0, subnormal, ±inf, NaN) and Lean `Floor.floor_never_binds` agree. My third flag above was wrong: I misread the generator's filter |
| S3 | **broke** (1 of 3) | E1's 1e-6 edge is equivalent: an exact check of every float spacing from 2^-60 to 2^2 finds no float distance between 1e-6 and its neighbours. E6 is equivalent (S2). Only the `CLEAN: FAIL` split was refuted. The known-bad now plants three survivors that really are data-equivalent: E3 (k = 100 from the ladder, a subnormal run time ≈ 4.94e-314 s, value 1e300: bound 2.71736e-22 vs 2.76677e-22), E10 (K = 9 on a row 9.5× over) and the split (FAIL vs CACHE). All three refuted (101) |
| S4 | **held** | largest raise: blind_sweep 52.4% → 56.4%, +4.0 points |
| K1 | **broke** | check_clean's base run is 1.0 s, not over 20 s; kernel_variants' full first run took about 7.7 min, not under 5 |
| K2 | **broke** | of the 10 sampled (seed 56), only 5 landed in code under test, and 4 of those were caught. The other 5 are in the self-test block (3 caught). Rate 4/5, Wilson 95% 38–96%: **a sample of 10 of 47, not a score** |
| L190 | **held** | `Centring.num_split` (induction) and `Centring.numerator_indep`: propext and Quot.sound only |
| L191 | **held** | `Centring.depends_without` (m = 0 on (1,5),(3,7): the numerator moves with c) and `free_with` (m = 2): no axioms |
| L192 | **held** | KnownBad57: errors 2, by-decide 2 (gate line 2be) |

**Rec 2's three scripts, finished.** kernel_spreads 9/40 → 28/33: its printed operands were unpinned (15 median mutants passed) and its bars were typed by hand. The S3 bar was 1.6267e-12 against the record's 1.6269208e-12, since v0+35 (102). The script now reads the bars from the record. kernel_variants 6/18 → 9/18: the printed bar is pinned. check_clean 225/331 → 288/438: a mode no block claims now exits 2 instead of running a silent full check; the three log self-tests fail when a given log path is ignored; the shorter self-test plants eight leaf faults and moves a value inside and outside every tolerance class. Its 150 gate survivors were replayed through CI's own 15 check_clean commands (`tests/ci_net_v0p56.py`), and 40 die there. Every survivor is now backed: CI, EQ-slice (equivalent), R1 no caller, R2 path always given, R3 failure text only, R5 a self-test's own fixture, R6 precision.json facts. That leaves **6 open gaps, named in records/open-gaps-v0p56.json and pinned**.

**[nobody asked] four of my own slips this turn:** E26's literal test said -4000.0 wasn't a constant (103); my mid-line comment switched off the record update for three runs (104); the page passed all 12 static gates with its grid broken (one extra closing tag, caught in the screenshot); the page's first split check compared a value with itself.

## GATE
GATE: PASS, 765 lines. Verdicts, as a multiset: +13 −2, each reviewed. Added: CALLS ORDER v0p56, WITNESS v0p56, MARKER 5950037, CI NET, EQUIVALENTS, KINDS6 ×5, SCORE SELF-TEST, and the kernel-spreads and shorter self-tests under their new text. Removed: those two lines' old text. The SCORE SELF-TEST's verdict words read "PASS FAIL FAIL" because its detail quotes the split's two classifications. It passes, and the words are tracked. Record 385 → 396. Untracked: 3, all named, none new. On the real log: VERDICTS PASS; both flips caught; FRAME, UNTRACKED and TABLE self-tests PASS. Whole-log diff against v0+55: every difference is this turn's. 3b: 682 → 695, all 13 new constants in Centring: my 4, 6 equation lemmas for `num` and `dev`, 2 private match equations, 1 proof aux.

## v0+56 · CI on the work commit
Run 50643347769 on 36c8a9f: **GATE: FAIL on both jobs** (Intel and AMD). The whole log matched the local one except E26's "cpu names 8" here vs "7" there: E26 counted this machine's own CPU name, and CI's machines are already on record. Gate line 4bg pins that line exactly (105). Fix: E26 counts the record's names only; 4bg repinned; its tracked verdict lines are unchanged (checked against the local log). The fix is its own commit, and it gets its own CI run.

## v0+56b · CI
Run 50645643431 on af460fd (the fix; its message has no skip marker, checked before committing): gate (A) on AMD EPYC 7763, gate (B) on AMD EPYC 9V74, both success. In each job's log: GATE: PASS; VERDICTS: PASS (396); MARKERS: PASS; UNRUN: PASS; KINDS6: PASS; EQUIVALENTS: PASS; WITNESS v0p56: held.
Harvests afterwards: unrun — 10 push heads since v0+54's calls, only the acknowledged ed9a65b without a run; witness — v0p56 held, live compare matches (161 pushes); ci_watch — run 50643347769's two failed jobs acknowledged with their reason (105), then PASS.
**machines — the harvest first FAILED.** It read run 50643347769 as an Intel disagreement, from a "CLEAN: FAIL" quoted inside score.py's self-test line. The run's gate had failed before the CLEAN step ran (106). Fixed: only a CLEAN line of its own counts (known-bad tests/machines_echo_v0p56.py, gate line 4bt). After the fix: MACHINES CHECK: PASS (7 CPU models reproduced, 0 disagreements, read 76 of 76 runs since the pin).
The verdict record gains 4bt's line (396 → 397). It was spliced from single-line runs of 4bg and 4bt into v0+56's gate log, and checked with --verdicts on the splice; this commit's own CI run is the full check.
