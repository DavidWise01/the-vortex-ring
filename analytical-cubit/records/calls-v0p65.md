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
