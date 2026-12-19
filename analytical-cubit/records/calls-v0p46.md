# v0+46 calls · written before any edit or run

## Flags first
- **Fixture routes, not temp folders, for two scripts.** Rec 2 says to run ci_watch and machines "against a fixture in a temp folder". In both, the faulted line is pure logic placed after network calls to `gh`. I move that logic into a function and give the existing self-test fixture data. The fixture is in memory, because the logic writes nothing; a temp folder would only add a file the check never reads. machines' harvest still writes records/machines.json; the function returns the dict before that write.
- **Build modes re-checked from committed records.** blind_sweep's and sign_modes' `--build` read /tmp run folders that no longer exist. The faulted lines only use committed records: blind_sweep's leave-one-out uses sign-modes-v0p41.json, and sign_modes' 33-coverage uses kappa-v0p39.json + jump-sim-v0p40.json. Each goes into a function; the self-test recomputes it from those records and must equal the stored value exactly. sign_modes' "fixed" half needs gone /tmp folders, so only the "random" half is recomputed. The faulted line serves both halves, so the random half is enough to see the flip.
- **check_clean's site** is in `--self-test-verdict`, which only CI ran. New `--fixture-log PATH` writes a log rebuilt from records/verdicts.txt. The gate then runs `--verdicts` on it (must PASS: the rebuild is exact) and `--self-test-verdict` on it (must catch).
- **The faulted lines move.** Refactoring moves code. The re-run finds each v0+45 fault by its exact comparison text and operator in the new source, and must find it exactly once. A count other than one is NO SITE, recorded, not guessed.
- **Pins use the printed precision**, which is the declared precision of these lines: kappa's ratio range at 2 significant figures, NORMS at 4. All three read frozen records, so CPU jitter can't move them. known_bad_steps is pinned by counting rows marked `<-- DIFFERS` (must be 0) and by its row/scorer counts.

## Calls
| id | call |
|---|---|
| P1 | All 3 VISIBLE faults (kappa_sweep:46, known_bad_steps:50, norms:20) become CAUGHT under the new pins |
| P2 | The pins pass unmutated, on the full gate and on CI |
| R1 | All 5 unreached sites get hits > 0 from their gate lines |
| R2 | All 5 then become CAUGHT |
| R3 | blind_sweep's leave-one-out and sign_modes' random 33-coverage, recomputed from committed records, equal the stored values exactly (a real bet: records may have moved since the builds) |
| F1 | The fixture log rebuilt from verdicts.txt gives back all 283 lines exactly |
| S1 | After this turn, the 16 second faults read CAUGHT 13 · NO SITE 3 · VISIBLE 0 · SILENT 0 |
| L158 | Lean: for any list of booleans, ones in the flipped list + ones in the list = its length |
| L159 | Lean: if exactly half are ones, flipping every entry keeps the count; for a nonempty list the flipped list still differs |
| L160 | KnownBad47: "if the chosen set changes, the count changes", rejected by `decide` on 2 concrete lists (one is jump_sim's 6/6 split) |

## Scores (appended after the runs)
| id | result | measured |
|---|---|---|
| P1 | **held** | kappa_sweep:46, known_bad_steps:50, norms:20 all CAUGHT under the pins (34, 27, 121 hits) |
| P2 | pending | the full gate and CI (below) |
| R1 | **held** | blind_sweep 12 hits, sign_modes 139, ci_watch 5, machines 7, check_clean 1 (were 0) |
| R2 | **broke, then fixed** | 4 of 5 CAUGHT on the first pass. check_clean stayed SILENT though reached: v0+45's rule took the LAST comparison on line 195, which is `rc == 1` inside `sys.exit(…)`, so the fault flips only the exit code, and 4ba read only the printout. 4ba now also requires the exit code to be 0; re-run: CAUGHT |
| R3 | **held** | leave-one-out (fixed and random) and random-mode 33-coverage {10: 32, 100: 33, 1000: 33} recompute from committed records exactly |
| F1 | **broke, then fixed** | first rebuild gave 284 lines: one real log line ("C1 SCORED LIT  p 3 over …: LIT LIT LIT") carries a pattern verdict AND a script verdict, and the rebuild wrote it twice. Now SV lines are written first and pattern rows only for what they don't already yield (one shared regex, VPAT): 283 of 283 |
| S1 | **held** | CAUGHT 13 · NO SITE 3 · reached 13 of 13 |
| L158 | **held** | `Count.swap_plus` |
| L159 | **held** | `Count.half_hides_swap`, `Count.swap_differs`, `Count.jump_sim_six` |
| L160 | **held** | KnownBad47: errors 2, by-decide 2 |

## Found on the way
- **The refind had to be amended before it was trusted.** The first pass gave NO SITE for 4 scripts: 2 matches on one line (check_clean, machines, norms) or 3 copies of the text in the new source (jump_sim). Amendment, before re-running those 4: take the LAST comparison on the v0+45 line (v0+45's own rule), and keep its position among identical texts, which must number the same in both sources.
- **Byte columns read as character columns** (mutate_gate.py, since v0+44). `ast` gives UTF-8 byte offsets, and `mutate` and `seg_of` sliced by characters. Checked every recorded fault: 1 of 29 sits on a line with non-ASCII before it (norms v0+45, line 20). By luck the slice still held the intended ` > `, so the intended comparison was flipped. Fixed with `chars()`, and the self-test has a two-byte known-bad: the old harness returns no site on it, the fixed one flips the intended comparison.
- **Exit codes are mostly unread by gate lines.** Lines of the form `x=$(a; b)` keep only the output, so a fault that changes only a script's exit code is invisible to them. 4ba now reads its exit code; the other lines don't (see recommendations).

GATE (local, v0+46): PASS · pins hold unmutated in 4ar, 4as, 4ai (P2 local half held) · 2au errors 2 by-decide 2 · 4ba fixture 283 → verdicts PASS, flip caught, exit code 0 ·
4bb CAUGHT 13 · NO SITE 3 · reached 13 of 13 · verdict compare 286 (283 + 3 new lines, all three predicted: VERDICTS and the flip self-test from 4ba, the refix summary from 4bb; 0 dropped) · labels 74 · report: no number moved

## v0+46b · CI (appended)
CI run 50419702338 on 27573bb: success, both jobs, one on Intel Xeon 6975P-C, one on AMD EPYC 9V74.
Each job: GATE: PASS · 2au errors 2 by-decide 2 · 4ba exit code 0 · 4bb CAUGHT 13 · NO SITE 3 of 16 · reached 13 of 13 · VERDICTS: PASS (286) · S1-flip self-test caught.
P2 **held** (pins pass on both machines). v0+45's open item 4.1 closed: the extended verdict compare is equal on Intel too.
ci_watch: PASS · machines: 108 jobs since the pin, 7 CPU models, 0 disagreements · machines --check: PASS.
