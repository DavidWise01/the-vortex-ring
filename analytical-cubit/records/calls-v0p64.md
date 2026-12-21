# v0+64 calls · committed alone and pushed alone, before any run

## Flags first
- **Two kinds of family.** Four claims are about a FAULT family: mask-83, mask-85 and together-97 (the shorter self-test's family: length, zero, lies) and implied-322 (the one-list faults on the table's and the verdict's runs). Three are about a DATA family: classes-104, classes-108 and classes-109 say a mutated statement counts the same as the original "for every class in precision.json", which is 7 classes. For those, the targeted input is a class, not a fault in check_clean.
- **The targeted fault for each claim** makes that claim's two parts differ and nothing else:
  - mask-83: `len-first`, the first length difference is named "len" (line 83's second part False, line 85's still True). This is v0+62's known-bad, now put into the family.
  - mask-85: `len-second`, only the second length difference is named "len" (line 85's second part False, line 83's still True).
  - together-97: `msg-one`, the "key only on one side" difference is worded otherwise, so a plant still gives exactly one difference but its message no longer matches.
  - implied-322: `tail#k`, on run k the first row that left has its last character changed. It no longer ends in the old verdict, but cutting the verdict off and adding the new one still gives the same arrived row.
  - classes-104, -108, -109: a grid of synthetic classes, abs and rel each from a short list running from 0 to large (rel below 1), every pair except both zero.
- **"Still holds"** means it holds under its old family AND its targeted input. A claim that breaks backs nothing. Each survivor it backed must then be killed by that targeted input (exit or printed output, compared with the targeted input alone), or it is open.
- **If a data claim breaks, the fix goes into check_clean itself.** The breaking classes join the self-test's class sweeps, so the gate kills those mutants, not only the measurement.
- **The fixed denominator.** A mutant this turn matches one of last turn's if its line's text, its change and its place among rows with the same text and change are all equal. Both turns' outcomes are read on that matched set only, so the two scores share one denominator. A changed line's old mutants drop out of it.
- **The Lean model.** A fault lands on run r; `seen` says which runs notice it. Local: `seen r`. Global: some run in the list notices it.

## Calls
| # | call |
|---|---|
| T1 | under its targeted input, mask-83, mask-85, together-97, implied-322 and classes-108 break; classes-104 and classes-109 still hold |
| T2 | every survivor a broken claim backed is killed: the four on lines 83 and 85 by len-first and len-second, the one in rows_paired by a tail#k fault, and the two on line 108 by the gate itself once the breaking classes join the sweep |
| T3 | known-bad: the claims run with the family alone all hold, and with the targeted inputs added mask-83 breaks; on v0+63's own source (from git), classes-108 holds over precision.json's classes and breaks over the grid. Control: classes-104 holds over the grid |
| T4 | KINDS14 open 0, unbacked 0, and no survivor rests on a claim that a targeted input breaks |
| F1 | fixed denominator: no mutant caught last turn, on an unchanged line, survives this turn (lost 0), and the score on that set does not fall; it rises by at least 2 |
| F2 | known-bad: the same comparison, on a copy of this turn's record with one matched caught mutant made to survive, reports lost 1 and fails |
| F3 | the headline (all code) score lands between 78.0% and 79.5% (AMBER: the new class line brings mutants I can't count before the run) |
| F4 | history (AMBER): from v0+56 to v0+63, no turn lost a caught mutant on an unchanged line |
| K1 | check_clean's mutation run finishes in under 35 minutes, on the first try |
| L214 | `Locality.local_global`: a fault seen on the run it landed on is seen by some run; no axioms |
| L215 | `Locality.global_not_local`: the reverse fails (runs [0, 1], seen only on run 1, landing on run 0); no axioms |
| L216 | KnownBad65, "seen somewhere means seen where it landed": 2 claims, both rejected by decide |

# Scores · appended after the runs (the calls above were committed alone as f6b2102 and pushed alone; GitHub's log: 2026-12-21T19:51:33Z)
| # | result | measured |
|---|---|---|
| T1 | **held** | widened, on this turn's source: mask-83 broken by len-first, mask-85 by len-first and len-second, together-97 by msg-one, implied-322 by tail#1–3; classes-104 and classes-109 hold over the 62-class grid. classes-108 breaks over the grid on v0+63's source; on this turn's it backs nothing, because its survivors are caught |
| T2 | **held** | killed: 83's two and 85's first by len-first, 85's second by len-second, rows_paired's by tail#1 (all by exit); line 108's two (`+ → -` and `2 * tol2 → 2 / tol2`) caught by the gate with the classes abs = rel/2 and abs = 4 in the sweeps |
| T3 | **held** | family alone: every fault claim holds; widened: mask-83 broken by len-first; v0+63's source (78b6d74): classes-108 holds over precision.json, broken over the grid; control classes-104 holds over the grid |
| T4 | **held** | KINDS14: 40 logic survivors, 34 killed by a one-part fault (5 by a targeted input), 6 backed by a claim that holds widened, resting on a broken claim 0, unbacked 0, open 0 |
| F1 | **held** | last turn's 916 code mutants, 913 on unchanged lines: caught then 712, now 716, gained 4, lost 0; 78.0% → 78.4% on that set |
| F2 | **held** | one matched caught mutant (line 18, and → or) made to survive in a copy of the record: lost 1, FIXED fails |
| F3 | **broke** | the headline is 719 / (928 − 5) = 77.9%, under the 78.0% floor I called. The new class line brought 15 mutants and only 3 are caught; the 2 synthetic classes are test data, and most changes to test data's own values survive |
| F4 | **held** | v0+56 → v0+63, seven turns, lost 0 in each (and v0+63 → v0+64 too) |
| K1 | **held** | 928 mutants in 1893 s, under 35 minutes, on the first try |
| L214 | **held** | `Locality.local_global`: no axioms, by recursion on membership, first try |
| L215 | **held** | `Locality.global_not_local`: no axioms |
| L216 | **held** | KnownBad65: errors 2, by-decide 2 (gate line 2bm) |

**[nobody asked]** The fixed score's history said 0 mutants gained from v0+61 to v0+62 and from v0+62 to v0+63. The two-fixture follow had reported 16 and 17 own-fixture survivors "caught by the gate now" in those turns, so both couldn't be true. The follow keyed a mutant by its place among the old turn's survivors but among all rows on the new side, and so it followed survivors onto caught twins. Recounted with one rule: 0 and 0. Those two LIT numbers are retracted (graveyard 122), and the follow is fixed: v0+63 → v0+64, 4 caught, the same 4 the fixed score gained.

## GATE
GATE: PASS, 894 lines, on the first run (1134 s). Verdicts, as a multiset: +21 −3, each reviewed. Added: CALLS ORDER v0p64, WITNESS v0p64, MARKER f6b2102, CLAIMS v0+64, CONJUNCTS v0+64 and its self-test, the follow line, KINDS14 with its self-test and check_clean row, FIXED v0+64, its self-test, FIXED HISTORY and its eight rows. Removed: the three KINDS13 rows (carried to KINDS14). Record 440 → 458. Untracked: 3, all named. On the real log: VERDICTS PASS; both flips caught; FRAME, UNTRACKED and TABLE self-tests PASS; the fixture log round-trips (458), REPORT: no number moved, LABELS PASS (84); VERDICT NAMES PASS (196 names, 0 collisions, 4 cut names listed). 3b: 723 → 727, Locality's 4. check_clean: 719 / (928 − 5) = 77.9% headline, 78.4% on the fixed set.
records/ci-expect-v0p57.json was rewritten in a clean checkout of this commit's files against this gate's log: CI EXPECT PASS, its self-test PASS.

## v0+64b · CI
Run 50899270077 on fcccba2 (message checked for skip markers before committing: none). Both jobs passed, on AMD EPYC 9V74 80-Core Processor and INTEL(R) XEON(R) PLATINUM 8573C. In each job's log: GATE: PASS; VERDICTS: PASS (458); KINDS14: PASS; CLAIMS v0+64: PASS; FIXED v0+64: PASS; VERDICT NAMES: PASS; CI EXPECT: PASS; MACHINES CHECK: PASS; UNRUN: PASS; WITNESS v0p64: held. The v0+63b records commit's own run (50861925898 on 8462f0c) had passed too.
Harvests afterwards: unrun — 34 push heads since v0+54's calls, only the acknowledged ed9a65b without a run. Witness — v0p64 held, and the live compare matches (185 pushes). ci_watch PASS. MACHINES CHECK: PASS (7 CPU models reproduced, 0 disagreements, read 93 of 93 runs since the pin).
