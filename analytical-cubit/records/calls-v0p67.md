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

# Scores · appended after the runs (the calls above were committed alone as 52bd209 and pushed alone; GitHub's log: 2026-12-22T02:34:30Z)
| # | result | measured |
|---|---|---|
| W1 | **held** | with the nearby search: v0+64 → v0+66's 4 moved twins found caught on lines 103 and 108; v0+62's 24 (those the v0+65 rule named) found caught on lines 399 and 401 |
| W2 | **held** | the margin probe deleted outright from line 104 in a planted copy: the 2 caught mutants inside it (`* → /` on its `*`, `1.5 → 15.0`) each have no twin. The `and → or` I listed in the flags is not caught to begin with, so it isn't one of them |
| W3 | **held** (AMBER call) | twins that survive, across the history: 29 → 1 (v0+58 → v0+59's `cases[:3]`, equivalent through zip). Mutants with no twin fell from 22 to 5 (18 in the older rounds, and v0+66's 4 moved ones): one moved outside its block, four whose two uses were merged into one; all 6 read (records/twins-read-v0p67.json) |
| W4 | **held** | v0+66 → v0+67: 60 dropped caught mutants, 60 caught twins by the rule, none needing a reading |
| E1 | **held** | with the outside-edge probe: allowance × 1.25, 1.5 and 2.5 caught by check_clean's six gate lines and differing in exact fractions; × 1.1 survives and is named |
| E2 | **held** | on v0+66's source (its own check.sh): × 1.25 and × 1.1 survive; × 1.5 and × 2.5 caught |
| E3 | **held** (AMBER call) | `<= → <` survives with the probe and without it (named both times); `>=`, `>`, `==`, `!=` caught |
| E4 | **held** | 0 of 81 caught mutants on the class lines rest on rounding; 10 claimed survivors, each proved for every class with a tolerance |
| K1 | **broke** | 998 mutants in 2324 s, 38.7 minutes, over the 36 I called. 42 more mutants than v0+66, and the class lines' new probes run in every class of both sweeps |
| L223 | **held** | `Step.inside`: no axioms, first try |
| L224 | **held** | `Step.past`, `Step.probe_class`: no axioms; z3 checks T·D ≤ T·(3·R) against the rational statement |
| L225 | **held** | KnownBad68: errors 2, by-decide 2 (gate line 2bp) |

**[nobody asked]** The mutation record keeps each line's first 140 characters, and the fixed set keys on them. A line edited only past character 140 keeps its old key, so its mutants are compared as if the line hadn't changed. Across the history that happened to 4 lines (one each in v0+57 → v0+58, v0+58 → v0+59, v0+59 → v0+60 and v0+62 → v0+63). The fixed set lost 0 in each of those rounds, so nothing hid there, but the blind spot is real. Found while planting this turn's known-bad, whose rows at first used whole lines and made every line of the file look rewritten. **[nobody asked]** The KINDS16 self-test was written under the old flag name and ran under `--self-test-kinds15`; fixed before the gate.

## GATE
GATE: PASS, 1063 lines (1762 s). The first full run was cut off partway by an environment restart and was rerun from the start; only the complete run counts. Verdicts, as a multiset: +30 −7, each reviewed. Added: CALLS ORDER v0p67, WITNESS v0p67, MARKER 52bd209, CLASS PROOFS v0+67, EXACT v0+67, CAUGHT BY ROUNDING v0+67, CLAIMS v0+67, CONJUNCTS v0+67 and its self-test, FIXED v0+67, the follow line, KINDS16 with its self-test and check_clean row, TWINS v0+67, TWINS SELF-TEST, TWINS HISTORY and its ten rows, WITHIN EDGE v0+67 and its self-test, STEP CLEARING v0+67. Removed: the three KINDS15 rows (carried to KINDS16), CLAIMS v0+66, and v0+66's class-logic lines (carried to v0+67). Record 485 → 508. Untracked: 3, all named. On the real log: VERDICTS PASS; both flips caught; FRAME, UNTRACKED and TABLE self-tests PASS; the fixture log round-trips (508), REPORT: no number moved, LABELS PASS (84); VERDICT NAMES PASS (246 names, 0 collisions, 4 cut names listed). 3b: 736 → 739, Step's 3. check_clean: 752 / (998 − 5) = 75.7% headline; on v0+66's mutants on unchanged lines 671 / 844 both turns.
records/ci-expect-v0p57.json was rewritten in a clean checkout of this commit's files against this gate's log: CI EXPECT PASS, its self-test PASS.

## v0+67b · CI
Run 50969933638 on 34a2a25 (message checked for skip markers before committing: none). Both jobs passed, both on Intel(R) Xeon(R) 6975P-C this time. In each job's log: GATE: PASS; VERDICTS: PASS (508); TWINS v0+67: PASS; WITHIN EDGE v0+67: PASS; STEP CLEARING v0+67: PASS; KINDS16: PASS; VERDICT NAMES: PASS; CI EXPECT: PASS; MACHINES CHECK: PASS; UNRUN: PASS; WITNESS v0p67: held. The v0+66b records commit's own run (on 3754ada) had passed too.
Harvests afterwards: unrun — 43 push heads since v0+54's calls, only the acknowledged ed9a65b without a run. Witness — v0p67 held, and the live compare matches (194 pushes). ci_watch PASS. MACHINES CHECK: PASS (7 CPU models reproduced, 0 disagreements, read 99 of 99 runs since the pin).
