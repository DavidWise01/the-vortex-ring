# v0+68 calls · committed alone and pushed alone, before any run

## Flags first
- **Where the mutation run's time goes (read from the tool, not yet measured).** For every mutant, the run executes all six of check_clean's gate lines from start to finish. That holds for caught mutants, and for mutants on lines no gate line ever executes. The class sweep itself is 18 evaluations of `within`: microseconds inside a run that takes about 2 seconds per mutant. Graveyard 127 blamed the class probes for v0+67's miss. That was a guess, and it is probably wrong: during that run I also ran other jobs that used both cores. I mean to measure it this time, per mutant, instead of guessing again.
- **So the run gets two changes, not one.** (a) Every row records its own seconds and the SHA-256 of its line's full text. (b) A mutant's gate lines stop at the first one that fails. A caught mutant is CAUGHT whichever line catches it. VISIBLE and SILENT need every line's output, and they only happen when no line fails, so every outcome is unchanged. Nothing else runs on this machine while it mutates.
- **The class sweep skips what's already decided, as asked.** Each loop becomes `for k, (c, t) in enumerate(cls.items())` and gets one new line, `if inout <= k: break`: once a class fails, the count can no longer reach len(cls), so the remaining classes are skipped. This adds two lines to check_clean, and everything after them moves down. The class lines become 103–104 and 109–110.
- **The whole-line key.** A row's key becomes (the SHA-256 of its line's full stripped text, change, place among the line's rows with that change). For older records, the hash is computed from that round's source in git, read by line number. Records stay compatible with the 140-character key, which keeps its pinned history.
- **The Lean model.** `within` loosened by K = k/q, at rel = R/D, with T = A + 10·R. The probe moves 1.25 × the edge, which is 5T / (4(D − R)). The loosened `within` holds there exactly when T·(5·q·D + 4·k·R) ≤ T·(4·k·D + 5·k·R) (cleared by hand; z3 checks it against the rational statement). For T > 0 that is 5·q·D ≤ 4·k·D + k·R, your K·(1 − rel) ≥ 1.25·(1 − K·rel) with denominators cleared.

## Calls
| # | call |
|---|---|
| H1 | under whole-line keys, the 4 lines edited only past character 140 (one each in v0+57 → v0+58, v0+58 → v0+59, v0+59 → v0+60 and v0+62 → v0+63) show as changed, and every caught mutant on them finds a caught twin |
| H2 | known-bad: a planted edit past character 140 on one line of v0+67's source is unchanged under the 140-character key and changed under the whole-line key; each of that line's caught mutants then needs a twin, and finds it |
| H3 | v0+67 → v0+68 under whole-line keys: lost 0, and every dropped caught mutant has a caught twin; v0+68's record carries a hash on every row, each equal to the hash of its line in the source |
| C1 | the mutation run finishes in under 35 minutes, on the first try (AMBER: under 25) |
| C2 | per-mutant seconds, measured: class-line mutants cost no more than the average mutant (within 10%), and caught mutants cost less than uncaught ones |
| C3 | outcomes are unchanged by the early stop: every mutant on a line whose text didn't change keeps v0+67's outcome (fixed set lost 0, gained 0 apart from the new code) |
| C4 | known-bad: a mutant that only the last class (syn-big) catches stays caught with the skip; with CC_DETAIL, a mutant the first class catches evaluates 1 class per sweep, not 9 |
| L226 | `Loose.caught_iff`: for T > 0, the probe is within (the mutant caught) exactly when 5·q·D ≤ 4·k·D + k·R; no axioms |
| L227 | control `Loose.quarter_half`: K = 5/4 at rel = 1/2 is caught, by decide; `Loose.tenth_half`: K = 11/10 at rel = 1/2 is not |
| L228 | KnownBad69, "a tenth too loose is caught": 2 claims (rel = 1/2 and rel = 0), both rejected by decide |

# Scores · appended after the runs (the calls above were committed alone as 071144e and pushed alone; GitHub's log: 2026-12-22T12:19:15Z)
| # | result | measured |
|---|---|---|
| H1 | **held** | re-keyed on whole lines, 4 lines were edited only past character 140: 292 (v0+58), 338 (v0+59), 386 (v0+60), 363 (v0+63). Their 30 caught mutants (13, 6, 6, 5) now drop out, and each finds a caught twin on the same line. Lost stays 0 in all 11 rounds |
| H2 | **held** | " (planted)" added to the end of line 101 in v0+67's source: the 140-character key drops 0; the whole line drops all 3 of its caught mutants, each needing a twin, each found caught |
| H3 | **held** | v0+67 → v0+68 on whole lines: 998 matched, lost 0; all 1283 valid rows of v0+68's record carry a line_sha, each equal to its line's hash |
| C1 | **held** (the AMBER part missed) | 1842 s, 30.7 minutes, under 35 on the first try, with nothing else running; not under 25 |
| C2 | **held** | 1283 mutants timed: mean 1.39 s; on the class lines 0.90 s (154), elsewhere 1.46 s; caught 0.99 s (752), not caught 1.96 s (531). Both sweeps, every class, in-process: 38 µs |
| C3 | **held** | v0+67 → v0+68: 998 on unchanged lines, caught 752 then and now, gained 0, lost 0 |
| C4 | **held** | the mutant only syn-big catches (line 109, `* → /`, `2 * tol2 → 2 / tol2`): the shorter self-test still exits 1. With CC_DETAIL: the original evaluates 9 classes at 10.0; line 103's `+ → -`, which the first class catches, evaluates 1 |
| L226 | **held** | `Loose.caught_iff`: no axioms. The first proof went through `decide_eq_decide`, which carries propext; it is now by cases. `cancel_add` is my own induction, because Nat.le_of_add_le_add_right carries propext |
| L227 | **held** | `quarter_half` and `tenth_half` by decide; z3: the probe's within equals the cleared form, the cleared form equals the rule for T > 0, and the rule equals K·(1 − rel) ≥ 1.25·(1 − K·rel) |
| L228 | **held** | KnownBad69: errors 2, by-decide 2 (gate line 2bq) |

**[nobody asked]** Graveyard 127's cause was wrong (129). Class-line mutants are the cheapest kind, not the dearest, and the sweeps take microseconds. The cost is the six gate lines each mutant runs. **[nobody asked]** class_logic's `--exact` read v0+65's source with this turn's class lines and pulled in the detail print on old line 110; it now skips detail lines. **[nobody asked]** The in-process timing of the sweeps varies run to run, so the gate pins its bound (under 1 ms), not its number.

# GATE · appended
GATE: PASS · 1098 lines · 1595 s · verdicts 508 → 524 (added 23, removed 7: the v0+67 names carried forward to v0+68) · VERDICTS, FRAME, UNTRACKED, TABLE self-tests PASS · fixture log 524 lines, REPORT no number moved · LABELS 84 · VERDICT NAMES 262, collisions 0

# v0+68b · CI
Run 51074397093 on 8d6f08f: both jobs passed (gate A, gate B; AMD EPYC 7763 and Xeon Platinum 8573C) · FULLKEY v0+68, SWEEP SKIP v0+68, LOOSE CLEARING v0+68, KINDS17 PASS on each · harvests: unrun PASS, witness v0p68 held (live 197 pushes), CI watch PASS, machines 101 of 101, 0 disagreements
