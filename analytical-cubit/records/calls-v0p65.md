# v0+65 calls · committed alone and pushed alone, before any run

## Flags first
- **The domain as stated is one point too wide.** A class with abs = 0 and rel = 0 has no tolerance at all. At that point the inside move is 0, the outside move is 0, the original says "not outside" (False), and `and → or` says True. So the claim "for every class with abs ≥ 0 and 0 ≤ rel < 1" is false for the two `and → or` mutants, at exactly that point. The domain I prove over is abs ≥ 0, 0 ≤ rel < 1 and abs + rel > 0: every class that has a tolerance. precision.json marks its tolerance-free class `none`, and the sweep skips it.
- **The proof is over the real numbers, and the code runs in floats.** The solver is z3 (nonlinear real arithmetic, a decision procedure, so "unsat" is a proof). The proof says what the arithmetic means, not what every float rounding does. The 62-class float grid stays as the float-side evidence.
- **How a statement becomes a formula.** `within(t, a, b)` is `|a − b| ≤ abs + rel·max(|a|, |b|)`. Each claimed mutant is the original line with one change. The claim is "for every class in the domain, the mutant's boolean equals the original's". A per-class equality is the same as an equal count over every set of classes. z3 is asked for a class where they differ; unsat proves there is none.
- **Division at rel = 1.** `out_d = 2·tol / (1 − rel)` has no value at rel = 1 (Python raises). z3 leaves x/0 unspecified, so a solver may pick any value there. That is exactly what makes "rel allowed to reach 1" unprovable, and the known-bad shows it.
- **A dropped mutant's counterpart.** Old and new lines are aligned by their text (difflib, over the lines that carry mutants). A caught mutant on an old line with no exact twin is dropped. Its counterpart is the mutant on the aligned new line with the same change and the same place among that line's mutants with that change. No counterpart, or one that survives, is named and fails.
- **No check_clean change this turn.** Nothing in these three items needs one, so there is no mutation run. The dropped check runs on the latest pair, v0+63 → v0+64, and over the history.
- **The Lean model.** A score k/n is lowered by adding m mutants, a of them caught, when (k + a)/(n + m) < k/n, written without division as (k + a)·n < k·(n + m) (n > 0).

## Calls
| # | call |
|---|---|
| P1 | z3 proves all 6 claimed mutants (line 104's two `+ → -` and its `and → or`, line 109's the same) equal to the original for every class with abs ≥ 0, 0 ≤ rel < 1, abs + rel > 0: 6 unsat |
| P2 | over the domain exactly as stated (abs = rel = 0 allowed), both `and → or` mutants fail with abs = rel = 0, and the four `+ → -` still hold |
| P3 | known-bad: with rel allowed to reach 1, z3 finds a counterexample for each outside-move `+ → -` and each `and → or` (4 sat), at rel = 1; the two inside-move mutants still hold |
| P4 | each proof takes under 10 s, and the 62-class grid agrees with every proof |
| D1 | v0+63 → v0+64: 3 dropped caught mutants, all on line 101, each with a caught counterpart |
| D2 | known-bad: the same check on a copy of v0+64's record with one counterpart made to survive names it and fails |
| D3 | history (AMBER): some earlier turn has a dropped caught mutant with no caught counterpart; each is named |
| L217 | `Denom.lowers_iff`: (k + a)·n < k·(n + m) ↔ a·n < k·m; no axioms |
| L218 | control `Denom.this_turn`: 716/913 → 719/928 lowers (by decide), and 3·913 < 716·15 |
| L219 | KnownBad66, "adding mutants never lowers the score": 2 claims, both rejected by decide |

# Scores · appended after the runs (the calls above were committed alone as 64270cb and pushed alone; GitHub's log: 2026-12-21T22:42:10Z)
| # | result | measured |
|---|---|---|
| P1 | **held** | the 6 claimed mutants, read from check_clean and its mutants, proved over abs ≥ 0, 0 ≤ rel < 1, abs + rel > 0 (a class may leave either field out): 6 unsat, z3 5.5.0 |
| P2 | **held** | over the domain as first stated, both `and → or` are sat at abs = rel = 0, and Python replays it (original False, mutant True); the four `+ → -` still unsat |
| P3 | **held** | rel allowed to reach 1: sat 4 (the outside moves and both `and → or`), proved 2 (the inside moves) |
| P4 | **held** | all six proofs together under a second; the 62-class grid agrees with each |
| D1 | **held** | v0+63 → v0+64: 3 caught mutants dropped, all on line 101, each with a caught counterpart on the rewritten line |
| D2 | **held** | one counterpart (line 101, drop not) made to survive in a copy of v0+64's record: named, fails |
| D3 | **held** (AMBER call) | named: v0+57 → v0+58 4 surviving, 4 none; v0+58 → v0+59 1 surviving, 6 none; v0+61 → v0+62 24 surviving, 8 none. The 24 read: tuple zeros became list indices (124); the other 5 surviving not read |
| L217 | **held** | `Denom.lowers_iff`: no axioms. The first proof used Nat.add_mul, which carries propext; it now goes through mul_comm and mul_add |
| L218 | **held** | `Denom.this_turn` and `this_turn_rate` by decide: 719·913 = 656447 < 716·928 = 664448, and 3·913 = 2739 < 716·15 = 10740 |
| L219 | **held** | KnownBad66: errors 2, by-decide 2 (gate line 2bn) |

**[nobody asked]** Over the reals, 2 of the 32 caught mutants on the class lines are the original: line 104 and line 109 `tol / 2 → tol / 1`, a move of the whole tolerance, which is exactly on the boundary and so inside. The gate catches them only because float rounding pushes a few classes' full-tolerance move just outside (exact and optimizer at 0.5, fit-slope at 0.5, residual at 10). A change in rounding would let them go. **[nobody asked]** My first counterpart rule paired lines by position inside a rewritten block and named 15 false losses (124).

## GATE
GATE: PASS, 965 lines, on the first run (1114 s). Verdicts, as a multiset: +16 −0, each reviewed. Added: CALLS ORDER v0p65, WITNESS v0p65, MARKER 64270cb, CLASS PROOFS v0+65 and its self-test, CAUGHT BY ROUNDING, DROPPED v0+65 and its self-test, and the eight DROPPED HISTORY rows. Record 458 → 474. Untracked: 3, all named. On the real log: VERDICTS PASS; both flips caught; FRAME, UNTRACKED and TABLE self-tests PASS; the fixture log round-trips (474), REPORT: no number moved, LABELS PASS (84); VERDICT NAMES PASS (212 names, 0 collisions, 4 cut names listed). 3b: 727 → 731, Denom's 4. check_clean unchanged: 719 / (928 − 5) = 77.9%; no mutation run.
records/ci-expect-v0p57.json was rewritten in a clean checkout of this commit's files (the workflow included) against this gate's log: CI EXPECT PASS, its self-test PASS.

## v0+65b · CI
Run 50921380754 on e42d83c (message checked for skip markers before committing: none). Both jobs passed, on AMD EPYC 9V45 96-Core Processor and INTEL(R) XEON(R) PLATINUM 8573C, each with z3-solver 5.5.0.0 installed. In each job's log: GATE: PASS; VERDICTS: PASS (474); CLASS PROOFS v0+65: PASS; DROPPED v0+65: PASS; KINDS14: PASS; VERDICT NAMES: PASS; CI EXPECT: PASS; MACHINES CHECK: PASS; UNRUN: PASS; WITNESS v0p65: held.
Harvests afterwards: unrun — 37 push heads since v0+54's calls, only the acknowledged ed9a65b without a run. Witness — v0p65 held, and the live compare matches (188 pushes). ci_watch PASS. MACHINES CHECK: PASS (7 CPU models reproduced, 0 disagreements, read 95 of 95 runs since the pin).
