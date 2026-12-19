# v0+50 calls · written before any harness change or mutant run (the exit-line trace above was a read-only prototype)

## Flags first
- **"Branch" is implemented as instruction coverage.** Python's BRANCH event reports jump offsets, not source spans, so instead each executed instruction is recorded once (sys.monitoring INSTRUCTION, switched off after its first hit) with its source position (co_positions). A mutant is reached iff an executed instruction lies inside the mutated expression's span. This is finer than branch coverage: it sees the `else 1` of `0 if ok else 1` (prototype: the `1` on drift_screen line 194 has its own instruction, never executed).
- **Constant folding.** `4 * 2.22e-16` compiles to one instruction spanning the whole product, so the lone `4` has none of its own. Rule: if no compiled instruction lies inside the node, use the smallest instruction that contains it; if none does either, fall back to the line mark.
- **The mutant's span is the expression being changed** (the BinOp, the Constant, the BoolOp, the UnaryOp), not the operator token.
- **The brute-force checks (rec 2) each test one written reason directly, with real floats or real inputs.**
  - A check that finds a counterexample turns that reason DEAD and the survivor back into a real gap.
  - Each check is listed below with its search, before running.
- **The rec-3 Lean is over integers.** A band [lo, hi] stands in for [s1/10, 10·s1] after scaling by a common positive denominator, which keeps order. The float version of the same claim is brute-force check E6.

## Calls
| id | call |
|---|---|
| B1 | Of the 8 survivors hand-classed E-gate in v0+49 (superseded L42, L45 ×2; drift_screen L191, L192, L193 ×3), 6 mark themselves N. The 2 that stay "code" are the guarded pair (L192's and L193's `and → or`), whose operands both run |
| B2 | Branch marks only refine: no mutant marked N by line becomes code, and no T mark changes |
| B3 | drift_screen's code-under-test count drops by ≥ 10 from 133 (f-string conditionals and failure text inside reached lines) |
| B4 | After re-marking, the "real gaps" count stays 0 in all four scripts (re-marking can't create a gap; it can only move survivors out of "code") |
| E1 | drift_screen L23, `abs(b - n) <= 1e-6` vs nextafter(1e-6, ±∞): for every integer n with 1 ≤ abs(n) ≤ 2^16 and every float b within 64 ulps of n ± 1e-6, the two comparisons agree |
| E2 | drift_screen L23, `4 * 2.22e-16 * abs(n)` vs nextafter(2.22e-16, ±∞): for every n with 1 ≤ abs(n) ≤ 2^16 and every float v within 64 ulps of n ± 4·2.22e-16·abs(n), the two agree |
| E3 | drift_screen L17, `N + 0.0` vs `N ± 5e-324`: equal for every row's real N at R = 1 and 32, and for 10^5 random N ≥ 2^-1000 |
| E4 | drift_screen L12, EPS and EPS_LD moved one float: on the real inputs, every risk flag is unchanged and the largest relative change in B1 is < 1e-12 |
| E5 | drift_screen L68, rel_tol moved one float: on the real record, stored and recomputed B1 differ by exactly 0 on every row, so any tolerance ≥ 0 agrees |
| E6 | variant_verdict L17, `max(…, 0)` vs `max(…, -1)`: over 10^6 random (s1, o) with o out of band, plus o one float outside each edge, the inner max is > 0 every time |
| E7 | E-arg: every gate call of these four scripts passes at most one argument |
| E8 | W: no gate line passes `--write` or `--build` |
| L172 | Lean: o outside [lo, hi] ⇒ max(lo − o, o − hi) > 0 |
| L173 | Lean: so max(·, 0) = max(·, −1) outside the band; and inside it the floor does bind (a positive control) |
| L174 | KnownBad51: "the floor binds for some out-of-band value", rejected by `decide` on o = 11 and o = 0 with band [1, 10] |

## Scores (appended after the runs)
| id | result | measured |
|---|---|---|
| B1 | **held** | 6 of the 8 v0+49 E-gate survivors now mark themselves N (superseded's FAIL-list print and both `else 1` constants; drift_screen's failure text and both `else 1` constants). The 2 left are the guarded pair. Bonus: variant_verdict's two `--write` indent survivors (v0+49 class W) also mark N |
| B2 | **held** | 0 mutants moved N → code; 0 T marks changed |
| B3 | **broke** | drift_screen's code count fell 133 → 130, not by ≥ 10. Its f-string conditionals sit in lines whose other parts all run, and only 3 sub-expressions were never executed |
| B4 | **held** | real gaps stay 0 in all four scripts |
| E1 | **held** | 0 disagreements in 67,633,152 comparisons |
| E2 | **held** | 0 in 67,633,152 |
| E3 | **held** | 0 of 100,404 values of N |
| E4 | **held** | 0 flags moved for the 3 survivors. EPS one float up moves no B1 at all: `k * e` with k = 10 rounds the one-float difference away. Proven not vacuous: EPS ×1.001 moves B1 by 1e-3 (self-test) |
| E5 | **held** | stored and recomputed B1 are equal on 201 of 201 rows |
| E6 | **held** | inner max > 0 on all 2,886,621 out-of-band pairs |
| E7 | **held** | 8 gate calls, none with more than one argument |
| E8 | **held** | none passes --write or --build |
| E9 | **added, held** | (not in the calls above: the guarded pair was the one reason without a search, so I added it after seeing B1's result) planted each `and → or` with a tampered record: PASS-word mutant prints PASS but exits 1; exit mutant exits 0 but prints FAIL; the unmutated control fails cleanly. The gate sees a failure every time |
| L172 | **held** | `Floor.out_of_band_pos`, propext + Quot.sound (its first two forms failed: omega ran before the goal was known, then omega can't see inside max) |
| L173 | **held** | `Floor.floor_never_binds`, `Floor.floor_binds_in_band` (control) |
| L174 | **held** | KnownBad51: errors 2, by-decide 2 |

## Where the 28 v0+49 survivors stand
- 8 mark themselves N now: 6 E-gate (B1) + 2 W (variant_verdict's indent).
- 20 stay in code under test: drift_screen 17, norms 1, variant_verdict 2. Each names its check in records/mutants-v0p50-marks.json, and every check is LIT.
- So every surviving mutant's reason is now a measurement (E1–E9) or a proof (Floor), not my say-so. The checker's self-test refutes three planted false reasons, so a LIT here is not silence.

## GATE
GATE: PASS, twice. The first log was overwritten by my own `--fixture-log` call (090); its verdicts had already compared identical. Second run: 626 lines, VERDICTS PASS (293 identical, +2 reviewed: `SV EQUIV CHECK :: PASS` and its self-test). Whole-log diff against v0+49: every difference is new this turn (2ay, 4bg, 4bh, counts +4 verdicts, +1 label, +1 known-bad, the extended self-test text). 3b: theorems 654 → 659 = Floor's 3 + 2 that Lean generated from `by omega` (`out_of_band_pos._proof_1_1`, `_1_2`), all inside the basics. Round trip on a scratch path passes. `--verdicts` also passes the overwritten file of bare verdict lines: it can't tell a run from its summary (T387).

## v0+50b · CI
Run 50501853494 on a14bf5b: gate (A) and gate (B) both success. In each job's log: GATE: PASS, VERDICTS: PASS (293), EQUIV CHECK: PASS (11 of 11 reasons hold). The brute-force searches give the same zero counts on CI hardware. ci_watch: PASS. machines: 120 jobs since the pin, 7 CPU models, 0 disagreements; --check PASS.
