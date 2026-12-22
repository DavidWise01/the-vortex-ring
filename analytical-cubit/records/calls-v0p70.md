# v0+70 calls · committed alone and pushed alone, before any run

## Flags first
- **The two workers.** Each worker gets its own full copy of the folder and takes the next mutant from a shared queue; rows are put back in mutant order. I read the six gate lines: none names a fixed /tmp path (one uses mktemp), so two copies should not collide. The base run and the tracing stay in the first copy, as before.
- **The known-bad for the copies has to be forced, not hoped for.** Two workers that shared one copy would only clash when their writes interleave. So the known-bad pairs a CAUGHT mutant with a SILENT one, and a barrier makes both workers write their mutant before either runs. In one shared copy, both runs then see whichever mutant was written last, so exactly one row of each pair comes out wrong. With two copies and the same barrier, none does.
- **The machine control has to come from the same sitting.** Last turn showed the machine's speed moves by a third between turns. So the 50-mutant re-sample (recommendation 2) runs first, serially, each line alone. It gives this sitting's serial cost per line, and that predicts what a one-worker run would take now. The two-worker wall time is judged against that prediction, not against v0+69's.
- **"Fail if the order differs" is a noisy test, and I'm changing it.** With 50 mutants, the last three lines catch a handful each, so their order can flip on one mutant. What matters is cost. The check fails if the order in use costs more than 5% over the best greedy order of the 50. It also reports whether the two orders are identical, and names any lines that moved.
- **The Lean statement needs two hypotheses.** With ε = e/f, the rule (f + e)·q·D ≤ f·k·D + e·k·R is monotone in ε only for 0 < f and R < D. When rel > 1, a larger ε can be *better* (k = 1, q = 2, D = 1, R = 3: ε = 1 is caught, ε = 0 is not). The proof will not use omega, which pulls in propext and Quot.sound, nor Nat.mul_assoc, which pulls in propext.
- **check_clean.py does not change again.** The run's rows are compared with v0+69's, and the survivors' backing carries over row by row, as last turn.

## Calls
| # | call |
|---|---|
| H1 | the two-worker run: all 1283 rows equal v0+69's (kind, line, change, text, mark, outcome, line_sha, line_nsha, by) |
| H2 | known-bad: 5 (CAUGHT, SILENT) pairs with a barrier: in one shared copy, 5 rows come out wrong (one per pair); in two copies, 0 |
| H3 | the 50 fresh rows (seed 70): the order in use costs at most 5% over their own greedy order (AMBER: the two orders are identical) |
| H4 | known-bad: with 4ay's and 4bk's costs swapped in a copy of the 50, the greedy order changes, the moved lines are named, and the order in use costs more than 5% over it |
| C1 | the two-worker wall time is at most 0.65 × this sitting's predicted one-worker time (AMBER: under 12 minutes) |
| C2 | under two workers each row takes longer: the not-caught mean rises 10% to 60% over this sitting's serial estimate |
| L232 | `Mono.smaller_catches`: for 0 < f, R < D and e′·f ≤ e·f′, `rule e f k q R D = true → rule e′ f′ k q R D = true`; no axioms |
| L233 | control: ε = 1/10 catches a tenth at rel = 1/2, derived from `fifth_tenth_half` through the theorem, not by decide |
| L234 | KnownBad71: "ε = 1/4 catches whatever 1/5 does" (a tenth at rel 1/2) and "R past D is fine" (k = 1, q = 2, D = 1, R = 3, ε = 1 → ε = 0), both rejected by decide |

# Scores · appended after the runs (the calls above were committed alone as 9747562 and pushed alone; GitHub's log: 2026-12-22T20:36:19Z)
| # | result | measured |
|---|---|---|
| H1 | **held** | 1283 rows against v0+69's 1283, rows that differ 0 on nine fields (kind, line, change, text, mark, outcome, line_sha, line_nsha, by) |
| H2 | **held** | one shared copy: 5 rows wrong, one per pair (the CAUGHT mutant, run on its SILENT partner: lines 18, 150, 268, 344, 366); two copies: 0 |
| H3 | **held** (the AMBER part broke) | the order in use costs +0.1% against the 50 fresh rows' own greedy order (limit 5%). Not identical: their order is 4ay 4bk 4bl 4ba 4bi 4ac; the last three moved |
| H4 | **held** | 4ay's and 4bk's costs swapped: greedy order 4bk 4bl 4ay 4ba 4bi 4ac, all six named as moved, the order in use costs 7.4% over it |
| C1 | **held** (and the AMBER part) | two workers: 576 s wall (9.6 minutes); this sitting's one-worker prediction 1097 s (the 50 fresh rows' line costs, v0+69's catching lines); ratio 0.53 |
| C2 | **broke** | each not-caught row took 1.390 s under two workers against this sitting's serial 1.307 s: +6%, under the +10% I called. The two cores barely compete |
| L232 | **held** | `Mono.smaller_catches`: no axioms. omega, Nat.mul_assoc and Nat.right_distrib all pull in propext, so `massoc` is by induction and `rdist` by commuting |
| L233 | **held** | `Mono.tenth_tenth_half` from `Near.fifth_tenth_half` through the theorem (1·5 ≤ 1·10): no axioms |
| L234 | **held** | KnownBad71: errors 2, by-decide 2 (gate line 2bs) |

**[nobody asked]** The first run of gate line 4cl failed inside the gate and passed outside it. The workers' known-bad starts gate lines from inside the gate, and those nested runs inherited the gate's exit record (EXF), so their own failures were written into, and cleared from, the gate's file. mutate_gate now drops EXF from the environment it hands to every run it starts; each bash makes its own (tombstone 133). **[nobody asked]** The known-bad's first version let the two writes race, so which row of a pair came out wrong changed between runs and broke its pin. The CAUGHT mutant now writes first, every time. **The 50's own extrapolation is biased:** 32 of its 50 rows are caught by no line, against 531 of 1283 in the record, so "for 1283 rows 1334 s" overstates. C1 is judged on 1097 s, which uses this sitting's line costs with every row's own catching line.

# GATE · appended
GATE: PASS · 1140 lines · 1084 s (the first start was stopped by me after gate line 4cl failed inside it: tombstone 133) · verdicts 549 → 559 (added 10, removed 0) · VERDICTS, FRAME, UNTRACKED, TABLE self-tests PASS · fixture log 559 lines, REPORT no number moved · LABELS 84 · VERDICT NAMES 297, collisions 0

# v0+70b · CI
Run 51171476165 on ce45c49: both jobs passed (gate A, gate B; both on AMD EPYC 7763), 41 minutes each against v0+69's 26 on EPYC 9V74 · WORKERS SELF-TEST, WORKERS v0+70, ORDER DRIFT v0+70 PASS on each (the forced clash ran live on both runners) · harvests: unrun PASS, witness v0p70 held (live 203 pushes), CI watch PASS, machines 105 of 105, 0 disagreements
