# v0+47 calls · written before any edit or mutant run (exit codes were measured first, read-only)

## Flags first
- **Retraction: v0+46's "3 of 22 capturing lines read an exit code" is wrong; it was 2.** My regex counted any `$?` on the line. 4ac has `rcl=$?`, but that `$?` is `tail -1`'s exit code, and `rcl` is never read again (1 occurrence in check.sh). So 20 of 22 dropped their scripts' exit codes, not 19. The LIT stamp on "19 of 22" (v0+46 ocho, ad #547) is retracted in WORKFLOW, not edited.
- **Measured before designing the wrapper:** every command inside the 22 captures exits 0 on a clean tree. known_bad_steps' 6-minute main run is the one exception to "measured": its exit code is assumed 0 and checked by the full gate. So the wrapper requires exit 0 everywhere, with no expected-failure list.
- **Wrapper design:** scripts/gate_lib.sh, sourced by check.sh and by the mutation harness.
  - `x CMD…` runs CMD. On a non-zero exit it prints `EXIT r from …` and appends that to a file.
  - `exok` fails if the file is non-empty, and empties it.
  - `exok` goes FIRST in each line's test chain, so it always runs and clears; a failure is never blamed on the next line.
  - `x` sits inside pipes (`x python3 … | tail -1`), so `tail` can't hide the code.
  - `VAR=… x python3 …` relies on bash exporting a function's temporary environment to its children. Tested before use.
- **Third fault rule** (fixed here, before any run):
  - Site: the LAST `sys.exit(…)` call in the script's source.
  - Mutation: argument E becomes `int(not (E))`; `sys.exit()` with no argument becomes `sys.exit(1)`.
  - No `sys.exit` call → NO SITE.
  - Run twice: once against the v0+46 check.sh (no wrapper), once against the new one. The old gate is the known-bad baseline; the expectation is that it mostly stays silent.
- **"Every comparison" for the full score:**
  - Mutants: every comparison operator occurrence in the file, flipped to its negation (== ↔ !=, < ↔ >=, <= ↔ >, in ↔ not in, is ↔ is not). A chained comparison gives one mutant per operator.
  - Unlike the site rules, nothing is skipped (argv and str operands included).
  - Score = killed ÷ (mutants − equivalent). Each survivor is examined by hand. An "equivalent" verdict is stamped AMBER unless proved.
  - Run on BOTH superseded and variant_verdict. The rec says one; the second costs seconds.

## Calls
| id | call |
|---|---|
| W1 | With the wrapper, the full gate passes unchanged: no EXIT line, same 286 verdicts |
| W2 | `VAR=… x cmd` passes VAR to cmd (tested before use) |
| T1 | Third fault, old gate: most reached exit flips are SILENT (I expect ≥ 10 of the reached ones) |
| T2 | Third fault, new gate: every reached exit flip is CAUGHT |
| T3 | Every script with a gate line has a sys.exit site (I expect 0 NO SITE) |
| M1 | superseded: 13 mutants; score ≥ 70% before any equivalents are removed |
| M2 | variant_verdict: 13 mutants (7 single + 3 chained ops + 3 other); score ≥ 70% |
| M3 | At least one survivor in each script is a real gap, not an equivalent |
| L161 | Lean: swap keeps the count ⇒ exactly half chosen, every length; with L159, an iff |
| L162 | Lean: so for odd lengths the swap always changes the count |
| L163 | KnownBad48: "some list with more than half chosen keeps its count when swapped", rejected by `decide` on [1,1,0] and [1] |

## Declared after the first exit-path results (appended; the calls above are unchanged)
The last-sys.exit rule put most sites in branches the gate never runs (6 of the first 8 scripts: build modes, failure branches, check_clean's
plain path, which only CI runs). A second sweep, declared here after seeing that: every `sys.exit` call that the script's own gate lines reach
(traced), flipped one at a time, scored against the v0+47 gate only. It is a stronger test of the wrapper. It is not a blind call.
| X1 | every reached sys.exit, flipped, is CAUGHT by the v0+47 gate |

## Scores (appended after the runs)
| id | result | measured |
|---|---|---|
| W1 | pending | the full gate (below) |
| W2 | **held** | `FOO=bar x bash -c 'echo $FOO'` prints bar; FOO unset afterwards; exit 3 survives `| tail -1`; exok fails once, then clears |
| T1 | **broke** | the last sys.exit is reached in only 7 of 16 scripts (9 sit in build modes, failure branches, or check_clean's plain path, which only CI runs). All 7 reached were SILENT under the v0+46 gate, but 7 < 10 |
| T2 | **held** | v0+47 gate: CAUGHT 7 of 7 reached |
| T3 | **held** | 16 of 16 scripts have a sys.exit |
| X1 | **held** | (declared after T1's run, not blind) 47 sys.exit calls, 28 reached by their own gate lines, CAUGHT 28 |
| M1 | **held** | superseded 13 mutants, 11 killed = 84.6% |
| M2 | **broke** | variant_verdict has 14 mutants, not 13 (line 17 holds three two-operator chains); 9 killed = 64.3% < 70% |
| M3 | **held** | real gaps: superseded L37 (split unchecked), both argv swaps (078); variant_verdict L18 (S3 words unchecked), L17 ×2 (branch never run on the real data), L41 (a write when not asked) |
| L161 | **held** | `Count.keeps_only_if_half`, `Count.keeps_iff_half` |
| L162 | **held** | `Count.odd_always_moves` |
| L163 | **held** | KnownBad48: errors 2, by-decide 2 |

## After fixes
- superseded 13 of 13. variant_verdict 15 of 15: the known input added to its self-test has a 15th operator. 0 judged equivalent.
- Fixes: both self-tests must print first (078); superseded's method/round-off split pinned; variant_verdict's S3 kept/SHRANK words pinned; a known input with one value out of band; and 4aq requires the plain run not to touch variant-verdict-v0p37.json (mtime).
- Gate lines: 4bc prints the three records; 4bd is the wrapper's own known-bad (exit 3 must be captured, fail exok once, then clear).

GATE (local, v0+47): PASS · W1 **held**: the only EXIT line in the log is 4bd's intended known-bad, so known_bad_steps' main run exits 0 too · 2av errors 2 by-decide 2 ·
4bc prints the three records as pinned · 4bd caught and cleared · verdict compare 288 (286 + 2 from 4bc: the two EXIT PATH summaries; 0 dropped) · report: no number moved

## v0+47b · CI (appended)
CI run 50433050934 on 30818b3: success, both jobs, one on Intel Xeon 6975P-C, one on AMD EPYC 9V74.
Each job: GATE: PASS · the only EXIT line is 4bd's known-bad (EXIT 3), caught and cleared · 2av errors 2 by-decide 2 · 4bc 28 of 28 · VERDICTS: PASS (288).
W1 holds on both machines too. ci_watch: PASS · machines: 112 jobs since the pin, 7 CPU models, 0 disagreements · machines --check: PASS.
