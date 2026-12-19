# v0+49 calls · written before any edit or mutant run (the counts below were measured read-only first)

## Flags first
- **Automatic scope.** Each mutant gets one of three marks, all mechanical:
  - **T:** the line is inside the self-test block, i.e. the body of the `if` whose whole test is a comparison with the constant "--self-test" (the swap rule's test).
  - **N:** the line is never executed by an unmutated, traced run of the script's own gate lines. The trace is a line-coverage set per base run.
  - **code:** everything else. That is reached code under test, and only survivors there are judged by hand.
  - Control: superseded and variant_verdict are re-run, and the automatic T marks must agree with v0+48's hand classes (v0+48 had no N mark).
- **Float break**, for every float literal c, four mutants: c×10, c/10, and the next representable float up and down (math.nextafter). Any mutant equal to c (0.0 ×10, 0.0 /10) is skipped as no change. The rec says "nextafter for thresholds". I apply it to every float and report the thresholds separately, because choosing "thresholds" by hand is a judgement this rule avoids.
- **Sizes before running** (arithmetic / constant / logic / float):
  - drift_screen: 31 / 188 / 56 / 69 floats → 276 (4an, gate line about 0.1 s);
  - norms: 2 / 32 / 2 / 4 floats → 16 (4ar, about 0.8 s, which includes ldx_sweep);
  - superseded: 9 / 12 / 8 / 3 → 12;
  - variant_verdict: 37 / 104 / 6 / 66 → 264. Most of variant_verdict's are in its own self-test inputs, so they will mark as T.
- **The rec's known-bad, before fixing it.** superseded retires a round-off entry only with `stake > STAKE_MIN` (0.1). Its self-test tries 0.05 and 42.3, both far from the edge. So I expect both nextafter mutants of STAKE_MIN to survive the first run. Then two checks: a stake of exactly 0.1 must be refused, and a stake of nextafter(0.1, 1) must be accepted. Re-run: both caught.
- **The Lean model of `ok = ok and X`:** Python evaluates X only when ok is True (for `or`, only when ok is False). A counted list `[A, B, C]` evaluates every element. The known-bad is about evaluation, not truth value.

## Calls
| id | call |
|---|---|
| A1 | the automatic T marks agree with v0+48's hand classes on superseded and variant_verdict (every v0+48 class-T survivor is marked T, and no hand-classed code survivor is marked T) |
| A2 | drift_screen has N-marked mutants: its gate line runs --self-test and --check only, so its build code is never run (I expect ≥ 30% of its mutants N) |
| D1 | drift_screen, reached code under test, first run: ≥ 70% killed over all four kinds together |
| D2 | norms, reached code under test: ≥ 80% killed (its NORMS line has been pinned since v0+46) |
| F1 | floats are the weakest kind in reached code under test, in at least 3 of the 4 scripts |
| F2 | superseded's STAKE_MIN nextafter up and down both survive the first run; with the two edge checks, both are caught |
| L168 | Lean: for a list of booleans, all true ↔ count of trues = length |
| L169 | Lean: dropping any one check changes the length, so a pinned "k of k" can't stay true after a check is dropped |
| L170 | Lean: an `and` chain evaluates every check when all are true; an `or` chain whose first check is true evaluates only that one |
| L171 | KnownBad50: "an `and` chain flipped to `or` still evaluates every check", rejected by `decide` on two lists |

## Scores (appended after the runs)
| id | result | measured |
|---|---|---|
| A1 | **broke** | 24 of 26 superseded rows agree; the 2 that don't are line 26, the `if sys.argv[1:] == ["--self-test"]:` line itself. v0+48's hand range started AT the if; the rule takes its body only. Both mutants were caught either way (085) |
| A2 | **broke** | drift_screen N = 135 of 533 = 25% (< 30%). The other three scripts have N = 0 |
| D1 | **broke** | drift_screen reached code under test, first run: 79/134 = 59%; 35 real gaps (thresholds the data never reaches, a --check comparison with no known-bad, three unpinned printed lines) |
| D2 | **held** | norms first run 19/22 = 86%; the 2 real gaps were one line printed from one frozen record (086) |
| F1 | **broke** | floats are the weakest kind in drift_screen (18/42) and superseded (1/4), but norms and variant_verdict have no float in reached code: 2 of 4, not 3 |
| F2 | **held** | STAKE_MIN ×10, next up and next down survived the first run (VISIBLE: only the printed threshold moved); with the two edge checks all 4 float mutants are caught. Planted by hand too, with 0.1 itself as the control (084) |
| L168 | **held** | `Checks.all_iff_count`, propext + Quot.sound only. Its first proof (simp) used Classical.choice; caught by #print axioms before the gate ran |
| L169 | **held** | `Checks.drop_changes_length` (same: first proof used choice, rewritten) |
| L170 | **held** | `Checks.and_all_pass_all_evaluated`, `Checks.or_after_pass_none_evaluated` |
| L171 | **held** | KnownBad50: errors 2, by-decide 2 |

## After the fixes, reached code under test (marks automatic; classes by hand, one rule each, in the record)
drift_screen 113/133 (20 equivalent, 0 real gaps) · norms 21/22 (1 equivalent) · superseded 20/23 (3 equivalent) · variant_verdict 55/59 (4 equivalent, unchanged this turn).
Fixes: drift_screen's self-test is a counted list (31 checks, pinned), with known inputs at every edge the data never reaches (exact()'s 3 and 4 ulp, at n = 1 and n = 2, and
its 1e-6 bar; k = 100 and 1000; STAKE_MAX exactly and one float below; the 32x bound at the slack and one float above; the zero test at 1e-6 and one above; G1's 1% edge),
and --check's comparison is now agrees(), fed the real stored record plus tampered copies; 4an pins the three DRIFT SCREEN lines. norms' summary is a function with a known
record. superseded: STAKE_MIN edge checks (9 checks, pinned).

GATE (local, v0+49): PASS · 3b theorems=654 outside-the-basics=0 · 2ax errors 2 by-decide 2 · 4an, 4al, 4ar pins hold · 4bf as pinned · the only EXIT line is 4bd's known-bad ·
the log differs from v0+48's only by design (new lines, counts) or timing · verdict compare 291 (289 + 2 from 4bf: the KINDS2 lines whose labels carry no underscore; 0 dropped) · report: no number moved

## v0+49b · CI (appended)
CI run 50490598197 on c0100a4: success, both jobs, one on Intel Xeon 6975P-C, one on AMD EPYC 9V74.
Each job: GATE: PASS · 3b theorems=654 outside-the-basics=0 · 2ax errors 2 by-decide 2 · 4bf as pinned · the only EXIT line is 4bd's known-bad · VERDICTS: PASS (291).
ci_watch: PASS · machines: 119 jobs since the pin, 7 CPU models, 0 disagreements · machines --check: PASS.
