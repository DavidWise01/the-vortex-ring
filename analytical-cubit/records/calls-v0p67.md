# v0+67 calls · committed alone and pushed alone, before any run

## Flags first
- **"Same token with the same text on either side," made countable.** I take 6 characters on each side of the replaced text, then count the matching characters running outward from the token on each side (left, read leftward, and right, read rightward). That gives a score from 0 to 12. A twin has the same change, the same replaced text and a score of at least 6. The search looks first on the aligned line, then on the other new lines of the same rewritten block. Each new mutant can be one old mutant's twin, once, taken greedily in order.
- **Why 6 and not 12.** This turn's 4 moved twins don't have identical surroundings. `tol / 2) and` became `d_in = tol / 2   #`, so the `/` scores 7 and the `2` scores 6. A 12 rule would miss them. The cost is that an unrelated token with similar surroundings can pass at 6. That's a false-twin risk, and I name it rather than hide it.
- **The deletion known-bad.** In a planted copy of this turn's code, the margin probe `and within(t, 10.0, 10.0 + 1.5 * d_in)` is deleted outright from line 104. Its caught mutants (`1.5 → …`, `* → /`, `and → or` on it) have nowhere to go, so each must be reported with no twin.
- **The outside-edge probe.** The edge for an upward move is tol / (1 − rel). Line 103 names it once (`edge = tol / (1 - t.get("rel", 0))`), line 104 adds `and not within(t, 10.0, 10.0 + 1.25 * edge)`, and lines 108–109 do the same at 0.5. As written, that move is 25% past the edge: out, by logic.
- **A within-loosening family, outside the mutation kinds.** The mutation tool has no comparison operators, so `<= → <` is not among its mutants. I write a small family by hand, all on `within`'s line: the comparator replaced (`<`, `>=`, `>`, `==`, `!=`) and the allowance scaled by K ∈ {1.1, 1.25, 1.5, 2.5}. Each runs through check_clean's six gate lines in a copy of the tree, and through the class sweep in exact fractions. This happens now, and on v0+66's source for the known-bad.
- **Where loosening becomes visible.** A loosened allowance K·(abs + rel·max) makes the edge K·tol / (1 − K·rel). The old outside probe (twice the edge) catches K ≥ 2 / (1 + rel), so 4/3 for the probe class at rel = 1/2. The new 1.25 × probe catches K = 1.25 through every class with rel > 0. K = 1.1 needs rel ≥ 0.545, which no class has.
- **The Lean model.** In the broken check (d_in = tol), the step and a half is 1.5·tol. With abs = A/D, rel = R/D and T = A + 10·R, that step is within exactly when T·D ≤ T·(3·R) (cleared by hand; z3 checks it). So it crosses exactly when T > 0 and 3·R < D, that is, rel < 1/3.

## Calls
| # | call |
|---|---|
| W1 | with the nearby search, the 4 moved twins v0+64 → v0+66 and v0+62's 24 are each found as a caught twin, no reading needed |
| W2 | known-bad: the deleted margin probe's caught mutants are each reported with no twin |
| W3 | (AMBER) in the history, the named losses fall from 29 to 1 (v0+58 → v0+59's `cases[:3]` inside zip, which stays named and read) |
| W4 | this turn's own rewrite (v0+66 → v0+67): every dropped caught mutant has a caught twin by the rule, none needing a reading |
| E1 | with the outside-edge probe: K = 1.25, 1.5 and 2.5 are caught by the gate and differ in exact fractions; K = 1.1 survives and is named |
| E2 | known-bad: on v0+66's source, K = 1.25 survives (and K = 1.1); K = 1.5 and 2.5 are caught |
| E3 | (AMBER) `<= → <` survives with the probe and without it, and is named; `>=`, `>`, `==`, `!=` are caught |
| E4 | catches that rest on rounding on the class lines stay at 0, and the class claims still stand (every claimed survivor proved) |
| K1 | the mutation run finishes in under 36 minutes, on the first try |
| L223 | `Step.inside`: if D ≤ 3·R, the broken check's step and a half is within; no axioms |
| L224 | `Step.past`: if T > 0 and 3·R < D, it is not within; no axioms. Control `Step.probe_class` (rel = 1/2): within, by decide |
| L225 | KnownBad68, "a step and a half always crosses": 2 claims, both rejected by decide |
