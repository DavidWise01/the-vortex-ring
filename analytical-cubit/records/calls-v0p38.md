# v0+38 calls — written before any run (2026-12-17)

## Flags first
- **Rec 1's premise is half right.** The ε·‖A‖ term is real (v0+37 traced v0+18's P(f) error to one 4.7e6-norm expm). But for v0+18, ε·N (N from run time, ≈ 2.5e6) and ε·‖A‖ (4.7e6) are the same size, so adding the norm term at most about triples v0+18's bound. It was missed by 2.7e5× (E1) and 6.3e5× (E5). The rest of the miss sits in the **operand**: E1 is read off a fitted vertex, and a 1.3e-9 error in P(f) became a 7.45e-4 move in E1, an amplification of about 6e5. That is the operand's **condition number**, not the norm. So the call below predicts the norm term brings back few direct-class verdicts, and the measurement decides.
- **"‖A‖" has two forms here.** scipy.linalg.expm(A): the 1-norm of its argument. sim/dot5.step: eigh(H) then exp(−iλΔt), so one step's leap is ‖H‖·Δt. The norm log records both, plus calls of neither kind (closed-form phases like exp(−iωt) are NOT captured; named in the board's blind spots).
- **32× cost, measured before running it all.** v0+18 took 36 s at 32× (18 s at 1×). Refinement isn't linear in every scorer, so the sweep runs cheapest first and each scorer's measured cost is logged before the next starts. v0+6b (93 s at 1×) goes last, and whether it's worth running gets decided from the costs the others actually showed.

## Calls
| id | call | confidence |
|---|---|---|
| N1 | every scorer gets a recorded largest-leap norm (expm argument 1-norm, or dot5's ‖H‖·Δt) from one instrumented 1× run | high |
| N2 | the largest norms belong to the expm family (v0+12 to v0+18 region, ~1e6); dot5 scorers stay ≤ ~10 | medium |
| N3 | refitting k on B = k·ε·(N + ‖A‖)·scale over the law class leaves k = 10 | high |
| N4 | with that bound, **fewer than 5** of v0+37's 35 outside-law verdicts come back inside it; v0+18 E1 and E5 stay outside | high |
| N5 | the k needed to cover every measured drift (law + direct) under the two-term law is ≥ 1e5, so a single law still can't absorb the direct class | high |
| N6 | KB: a planted drift above the two-term bound in the law class makes calibration refuse its k | high |
| T1 | the direct class at 32×, cheapest first: no verdict flips in double vs long double | high |
| T2 | the largest 32× stake among measured scorers stays under 0.1 except precision_probe Z2 (≈ 0.13 at 1×) | medium |
| T3 | v0+6b is not worth its 32× cost (stated with the measured per-scorer cost ratio) | medium |
| L134 | Lean: d₁ ≤ k·N and d₂ ≤ k·A ⇒ d₁ + d₂ ≤ k·(N + A) | high |
| L135 | Lean: the two-term bound dominates each one-term bound (k·N ≤ k·(N+A), k·A ≤ k·(N+A)) | high |
| L136 | KnownBad39: "a bound on steps alone covers one long leap" (N 1, A 1000, k 10, leap error 500) and "covering the sum covers each term's own bound" (d₁ 15, d₂ 0, N 1, A 1, k 10) | high |

## Scores (appended after the runs; the calls above are unedited)

| call | result | stamp |
|---|---|---|
| N1 | 29 scorers logged, all rc=0 (records/norms-v0p38.json). Largest: v0+20 4.05e7; smallest nonzero: v0+11 6.29 | LIT |
| N2 | **Wrong on the dot5 side.** The expm family is largest (1e7 to 4e7), but dot5 scorers are NOT ≤ ~10: ‖H‖·Δt reaches 2.6e6 (v0+8, v0+9, v0+10) and 6.3e5 (v0+1, v0+2, v0+5 to v0+7). Only v0+3, v0+4, v0+4b (≤ 200), v0+11 and v0+31 (6.3) and the closed forms are small. Tombstone 054. | DEAD |
| N3 | two-term refit, law class: k = 10 (worst v0+5 S1, 1.439 → 1.429 at k = 1) | LIT |
| N4 | 2 of 35 come back inside (v0+13 Q2, v0+30 A4s); 33 stay out, incl. v0+18 E1 and E5 | LIT |
| N5 | k to cover every measured drift under the two-term law: 10⁷ (v0+18 E5, 1.25e6× its two-term bound at k = 1) | LIT |
| N6 | self-test: 0.5·ε·‖A‖ from one leap over a one-step run is missed by the step term and covered by the two-term bound; a planted drift 1e4× the two-term bound makes calibration refuse every k ≤ 1000 | LIT |
| T1 | 32×, double vs long double, 10 scorers (v0+31, v0+16, precision_probe, v0+17, v0+11, v0+15, v0+30, v0+14, v0+19, plus v0+18 from v0+37): **65 verdicts, 0 flipped** | LIT |
| T2 | **Wrong on a retired verdict.** Live verdicts: the largest stake toward the bar is 0.067 (precision_probe Z2b), so all are under 0.1. But v0+15 S5, retired in v0+30 for its window method, moves **0.771** of the way to its bar at 32×. Its replacement v0+30 S5s moves 0.000. | DEAD (on S5) |
| T3 | Measured long-double cost at 32×: 40 to 141 s per 1×-second (v0+11 40, v0+19 44, v0+17 48, v0+15 50, v0+14 79, v0+30 82, v0+31 87, v0+16 141). For v0+6b (93 s at 1×) that is roughly 1 to 3.6 hours in long double alone. Not worth it until a cheaper long-double path exists. | LIT |
| L134 | `TwoLaws.covers_sum` | LIT* |
| L135 | `TwoLaws.dominates`, plus `leap_needs_its_term` | LIT* |
| L136 | KnownBad39: errors=2, by-decide=2 (gate line 2am) | LIT* |

*LIT once the full gate passes.

## Observed and done (not called)
1. **Direction matters for the stake** (Lean L128 said so in v0+36): precision_probe Z2's 32× stake is 2.43, but its operand moved AWAY from its bar (a − b: −6.7e-5 → −2.3e-4, staying below as recorded). The sweep now reports `stake_toward` too: only movement toward the bar counts, with a known-bad (a full move away must count 0). The screen clears on `stake_toward`. records/ldx-sweep-v0p38.json recomputes the 1× rows from the same runs, so v0+37's file stays as it was.
2. **v0+30's retirement of v0+15 S5 now has a precision reason too:** the old window moves 77% of the way to its bar under long double at 32×, the stated-anchor replacement 0%.
3. **The two-term bound flags one more law-class verdict at 1×:** v0+21b S1 (norm 9.9e6). It's already cleared by the variant-verdict rule, so the open list doesn't change.
4. **Not run:** v0+12, v0+13, v0+21, v0+20, v0+10, v0+6b at 32× (55 direct verdicts unscreened at 32×). Estimated long-double cost from the rates above: v0+12 ~8 to 27 min, v0+13 ~16 to 56, v0+21 ~19 to 66, v0+20 ~20 to 70, v0+10 ~37 to 130, v0+6b ~1 to 3.6 h.
5. **Process:** a double runner was stopped once its long-double partner fell behind (unpaired doubles are wasted work); one long-double worker was stopped after it started duplicating the other's list.

Correction to item 4 (appended): the rates above are already per 1×-second at 32×, so the estimates are t1 × (40 to 141) s: v0+12 ~4 to 14 min, v0+13 ~8 to 28, v0+21 ~9 to 33, v0+20 ~10 to 35, v0+10 ~19 to 66. I had doubled every range except v0+6b's (~1 to 3.6 h, which stands). Together, the five non-v0+6b scorers are ~50 min to ~3 h in long double, plus about a third of that in double.

GATE v0+38: PASS (233 verdict lines unchanged; 3b: 561 theorems, 0 axioms outside the basics; 2am 2/2; 4ar: norms self-test PASS, 32x sweep 65 verdicts flipped 0). L134–L136 LIT* → LIT.

## v0+38b · after CI 50215983473 (dot-gate PASS, jobs A and B)
CPUs: AMD EPYC 7763 64-Core Processor ;AMD EPYC 7763 64-Core Processor ; Gate line 4ar reprinted the norm record and the 32× sweep (65 verdicts, 0 flipped) on both jobs; the norm logger's known-bad passed there too. The sweeps themselves ran only on this machine.
