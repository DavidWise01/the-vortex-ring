# v0+48 calls · written before any edit or mutant run (the counts and the exit-status table below were measured read-only first)

## Flags first
- **13 unpinned pairs on 12 lines, not 11 lines.** v0+47's regex counted 13 pooled lines and 2 pinned (4al, 4aq). But 4aq holds two pairs: variant_verdict, which is pinned, and ldx_sweep, which is not. Unpinned: drift_screen (4an), ladder_v0p35 and kernel_spreads (4ao), kernel_variants (4ap), ldx_sweep (4aq), norms (4ar), kappa_sweep (4as), jump_sim (4at), sign_modes (4au), mode_policy (4av), blind_sweep (4aw), mutate_gate (4ax), known_bad_steps (4ai).
- **Rec 3's model is not Python's.** Measured with real processes:
  - `sys.exit(E)` gives status 0 for None; n mod 256 for an int (bools included); and 1 for anything else, however falsy.
  - So `E → int(not E)` leaves the status UNCHANGED for 256, "", 0.0 and [].
  - In real Python, rec 3's known-bad sentence ("flipping an exit can leave its status unchanged") is TRUE.
  - Plan: prove the rec's claim inside its own 0/None model, where it holds. Prove Python's real rule, with the exact set of no-op inputs. KnownBad49 then holds two false claims in the REAL rule: "flipping exit(256) changes the status" and "flipping exit('') changes the status".
- **Our own exits are safe from it.** All 47 sys.exit arguments in the 16 gate scripts are 0/1 literals (14), 0-or-1 conditionals (30), or calls returning only 0/1 (3: check_clean's rc and labels(), machines' check()). So v0+47's 28/28 stands.
- **Split design.** Each command in a pooled line gets its own capture, and the old variable is rebuilt by joining the non-empty captures with newlines. The printed output should then be byte-identical to `$(a; b)`, which I check by diffing the whole gate log against v0+47's.
  - Pin per pair: "SELF-TEST" in the self-test capture and NOT in the plain one. This replaces nothing: 4al's and 4aq's `head -1` pins stay.
- **Swap fault**, fixed here: in each pooled script, the first comparison whose text contains the literal `"--self-test"` is flipped (== ↔ !=, in ↔ not in). Scored against the v0+47 gate and the v0+48 gate, all 15 pairs: the 13, plus superseded and variant_verdict as controls, already pinned.
- **Kinds of break for rec 2** (superseded, variant_verdict), each a separate mutant:
  - arithmetic: + ↔ -, * ↔ /;
  - constants: every int literal c → c+1 and c-1. Bools are excluded (they belong to logic). Float literals are SKIPPED: the rec names 0 ↔ 1 and ±1, which are integer moves; 16 floats are left out and named in the record;
  - logic: and ↔ or per and/or node, and each `not` dropped.
  - Sizes before running: superseded 8 arithmetic, 12 constant, 7 and/or, 5 not = 32. variant_verdict 20 arithmetic, 46 constant, 3 and/or, 4 not = 73.

## Calls
| id | call |
|---|---|
| P1 | The split leaves the gate log byte-identical to v0+47's, apart from lines that are new by design |
| P2 | v0+47 gate: the swap fault is VISIBLE or SILENT in all 13 unpinned pairs; CAUGHT in the 2 controls |
| P3 | v0+48 gate: the swap fault is CAUGHT in all 15 |
| K1 | arithmetic: ≥ 80% killed in both scripts |
| K2 | constants: the lowest-scoring kind in both (I expect < 70%: an index ±1 often goes unnoticed) |
| K3 | logic: ≥ 80% in both |
| K4 | at least one equivalent mutant appears among the constants (e.g. a ±1 on a print width) |
| L164 | Lean, in the rec's model (status 0 for 0/None, else 1): the flip always changes the status |
| L165 | Lean, Python's rule (None → 0, int n → n mod 256, else 1): the flip leaves the status unchanged EXACTLY for nonzero ints ≡ 0 mod 256 and for falsy non-ints |
| L166 | Lean: for E ∈ {0, 1} (every exit in our gate scripts) the flip always changes the status |
| L167 | KnownBad49: "flipping exit(256) changes the status" and "flipping exit('') changes the status", both rejected by `decide` |

## Amendment before any run
The swap-site rule as written ("text contains the literal") picked mutate_gate.py line 261, which is the new swap_site function itself: its
search string contains the literal. Amended before any mutant ran: the comparison must have a string constant equal to `--self-test` among its
operands. With that, mutate_gate's site is its own `if "--self-test" in sys.argv:`. The other 14 sites are unchanged.
Second amendment, also before the swap run: the first amendment's own line (`y.value == "--self-test"`) is itself a comparison with that
constant, so it matched again. The rule now also requires the comparison to be an `if` statement's whole test. mutate_gate's site is now its
main `if "--self-test" in sys.argv:`; the other 14 are unchanged. (The kinds run, already started, does not use this rule.)

## A race I caused (appended)
The swap run started at 03:08:03, before the second amendment was written, and loaded the rule with only the first amendment. So for mutate_gate
it flipped line 261, inside the rule function, which no gate line runs: SILENT on both gates. The other 14 sites are identical under both
rules. mutate_gate is re-run alone after the full run ends; its first row is replaced in the record, and this note says so.

## Scores (appended after the runs)
| id | result | measured |
|---|---|---|
| P1 | pending | 11 fast split lines print byte-identically to v0+47's log; 4ai and the whole log are checked by the full gate below |
| P2 | **broke** | v0+47 gate: VISIBLE 10, CAUGHT 5. Already caught: the 2 controls, plus drift_screen (its plain call is `--check`), ldx_sweep (its plain call writes to LDX_OUT) and mutate_gate (also called with --second, --refix and --exit, which run the self-test under the swap). A swapped call there does something different, not merely the other's job |
| P3 | **held** | v0+48 gate: CAUGHT 15 of 15 (mutate_gate re-run alone after the race; see above) |
| K1 | **broke** | arithmetic, first run: superseded 6/8 = 75%, variant_verdict 13/20 = 65% (both < 80%) |
| K2 | **held** | constants are the lowest kind: variant_verdict 18/46 = 39%; superseded 7/12 = 58%, tied with logic on the whole file, lowest in code under test (2/4) |
| K3 | **broke** | logic, first run: superseded 7/12 = 58% on the whole file (the `ok = ok and` chains, 082); variant_verdict 6/7 = 86% |
| K4 | **held** | equivalents among constants: failure-branch exit codes (the branch also prints FAIL, which the gate rejects) and the out-of-band `max(…, 0)` floor (never binds) |
| L164 | **held** | `ExitFlip.rec_flip_moves` (the rec's 0/None model) |
| L165 | **held** | `py_noop_256`, `py_noop_falsy`, `py_noop_int` (every nonzero n ≡ 0 mod 256), `py_flip_moves` (all other args move): exactly the no-op set |
| L166 | **held** | `gate_exits_move` (0 and 1) |
| L167 | **held** | KnownBad49: errors 2, by-decide 2 |

## After the fixes (kinds), code under test, equivalents set aside by name in the record
superseded: arithmetic 5/5 (1 equivalent), constants 2/2 (2), logic 7/7. variant_verdict: arithmetic 20/20, constants 31/31 (3), logic 3/3.
The whole-file numbers stay lower: those survivors are mutations of the self-tests' own inputs (class T in the record), which is a different
question from whether the code under test is checked.
Fixes: counted self-test checks, pinned in 4al (7) and 4aq (15); superseded's bogus-tag case given a kind, and each case asserting its own
message (082); variant_verdict known inputs at each band edge, at the filter edges with an in-band neighbour, at S3's boundary, and one where
s1's own slack would win; superseded's live count checked against verdict lines − retired (with a planted off-by-one as its known-bad).

GATE (local, v0+48, first run): **FAIL**. 3b: "OUTSIDE ExitFlip.py_flip_moves uses Classical.choice". L165's proof was true, but not constructive. Rewritten
with explicit rewrites, checked with #print axioms (propext, Quot.sound), and the gate is re-run (083). Everything else in that run's log differs
from v0+47's only by design or by timing: P1 **held**. The 12 split lines print what they printed, apart from the two self-tests' new counts.
GATE (local, v0+48, re-run after the fix): PASS · 3b theorems=640 outside-the-basics=0 · 2aw errors 2 by-decide 2 · 4be as pinned · the only EXIT line is 4bd's
known-bad · verdict compare 289 (288 + 1 from 4be: the SWAP FAULT summary; 0 dropped) · report: no number moved

## v0+48b · CI (appended)
CI run 50441152974 on 32e9e26: success, both jobs, both on Intel Xeon 6975P-C.
Each job: GATE: PASS · 3b theorems=640 outside-the-basics=0 · 2aw errors 2 by-decide 2 · 4be SWAP FAULT … CAUGHT 15 · the only EXIT line is 4bd's known-bad · VERDICTS: PASS (289).
ci_watch: PASS · machines: 116 jobs since the pin, 7 CPU models, 0 disagreements · machines --check: PASS.
