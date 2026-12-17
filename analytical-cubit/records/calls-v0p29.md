# Calls · analytical cubit · v0+29 · 2026-12-17 (appended; v0 to v0+28b untouched)

## Flag before calls (CONTINUANCE)
Rec 2's premise, "tighten the search's tolerance", holds for only 1 of the 8 growing verdicts (v0+11 P4: `minimize_scalar`, default
xatol 1e-5, and its moves are ~1e-5). The other 7 are ripple AMPLITUDES (v0+14 A1 A4 A6, v0+15 S1 S5 S6) or fitted slopes (v0+5 S1).
The amplitude is fitted in a window ANCHORED at the vertex rounded to 1e-3, and the vertex is a quadratic fit on a fixed grid with no
tolerance at all. So the best derivation of the guess: when the vertex crosses a 1e-3 rounding edge, the window jumps and the amplitude
jumps with it. The test: hold each anchor fixed at its 1× value and re-fit at 8×, 16×, 32×. For P4, tighten xatol 100× (1e-7).

## Rec 1 · Z2 that makes noise at every step, and a known-bad check at 1× and 16×
New known-bad Z2b in the probe: anchor shifts ±1e-6 and ±1e-5 (ten times Z2's), same bar (both spreads > 1e-3). Z2 itself is left as
it was (its line is a record) and retired at 16× in the new check, with tombstone 040 as the reason.
`scripts/known_bad_steps.py`: finds every verdict whose message says KNOWN-BAD, runs the cheap scorers holding one at 1× and at 16×,
and fails if any known-bad line differs between the two (Z2 at 16× excepted, named).
| id | call | scored by |
|----|------|-----------|
| Z1 | Z2b PASSes at 1×, 8×, 16× and 32×, both spreads ≥ 3× the bar at every step | probe at 4 steps |
| Z2 | The known-bad step check finds ≥ 15 known-bad verdicts in the cheap scorers, and every one but Z2 holds at 16× | known_bad_steps.py |
| Z3 | KNOWN-BAD of the check: a planted 16× output where one known-bad line flips must make it FAIL | --self-test |
| Z4 | The gate's 221 lines are unchanged, plus one new line (Z2b) | gate |

## Rec 2 · the growing 8
| id | call | scored by |
|----|------|-----------|
| G1 | With each anchor fixed at its 1× value, at least 5 of the 7 amplitude-based verdicts settle (order ≥ 0.8 from 8×→16×→32×) | anchor probe |
| G2 | With the scorer's own anchors, the probe reproduces the v0+28 values (same moves, to 1e-12 relative) | anchor probe |
| G3 | The vertex (unrounded) itself settles: order ≥ 0.8 | anchor probe |
| G4 | v0+11 P4 with xatol 1e-7 settles (order ≥ 0.8) | P4 probe |

## Rec 3 · Lean: a reversing path can converge
Moves |x_{k+1} − x_k| ≤ C·q^k with q < 1 (in integers: q = 1/2, units scaled). Then every later point stays within the tail sum 2·C·q^k
of x_k, whatever the signs. Integer form: if |x_{k+1} − x_k| · 2^k ≤ C for all k, then |x_n − x_k| · 2^k ≤ 2C for all n ≥ k.
| id | call | scored by |
|----|------|-----------|
| L107 | The shrinking-interval bound above, for every n ≥ k, by induction on n | Lean, no decide |
| L108 | A concrete reversing path (+8, −4, +2, −1, … in units) stays inside it (decide on 8 steps) | decide |
| L109 | KNOWN-BAD (KnownBad30): "a path that reverses doesn't converge" (the concrete path reverses at every step yet stays within 2C·2^-k) and "the limit lies between the last two points" (it can lie outside them). Both FALSE | exactly 2 errors |

---
## Scores (appended after the runs; the calls above are unedited)
| id | verdict | what happened |
|----|---------|---------------|
| Z1 | **LIT** | Z2b spreads: 1× 3.0e-2 / 6.2e-2 · 8× 3.9e-2 / 3.1e-2 · 16× 1.0e-2 / 1.1e-2 · 32× 1.0e-2 / 3.0e-2. Lowest 1.0e-2: 10× the bar (Z2 beside it: 1.4e-3 / 8.7e-4 at 16×, FAIL) |
| Z2 | **LIT** | 24 known-bads in 17 cheap scorers; all but the excepted Z2 give the same answer at 1× and 16× (5 m 46 s). 9 scorers not run, named. The finder only sees a known-bad whose message says KNOWN-BAD on the same line as its call |
| Z3 | **LIT** | self-test: a planted flip FAILs, a missing line FAILs, the named exception passes |
| Z4 | **LIT** | gate PASS; 222 verdict lines = the 221 + "Z2b PASS" |
| G1 | **LIT** | anchors held at their 1× values: v0+14 A1 (order 2.02), A4 (1.71), A6 (0.88), v0+15 S1 (0.88), S6 (2.00): 5 of 5 measured settle. With the scorers' own anchors the same five grow (−1.49, −0.18, −1.20, −1.20, −1.20). Not measured: v0+15 S5 (T_R 6.36 isn't in the probe), v0+5 S1 (a leak slope, not an amplitude) |
| G2 | **LIT** | own anchors reproduce v0+28 exactly (A1 moves 0.827 / 0.090 / 0.253; A4 0.000547127 at 32×) |
| G3 | **LIT** | the unrounded vertex settles in all 7 configurations (orders 1.72–2.01). Its 1e-3 rounding is what jumps: soft-18's anchor goes 16.323 → 16.323 → 16.324 |
| G4 | **DEAD** | v0+11 P4 at xatol 1e-7: moves 3.0e-6, 1.9e-6, 9.2e-6, order −2.26. A tolerance 100× tighter didn't settle it ~~> 041 |
| L107 | **LIT** | ShrinkPath.stays_inside: |x(j+1) − x(j)|·2^j ≤ C for all j ⇒ |x(n) − x(k)|·2^k ≤ 2C for all n ≥ k; by induction (partial_bound), no decide |
| L108 | **LIT** | alt: 0, 256, 128, 192, 160, 176, 168, 172, 170 reverses every step, C = 256, stays inside (decide) |
| L109 | **LIT** | KnownBad30: 2 errors, 2 by decide |

**Appended reading of Rec 2:** your guess was right in substance, and wrong about which search. The growth came from the amplitude fit's
window anchor (the vertex rounded to 1e-3), not from any optimizer tolerance. When finer steps move the vertex across a 1e-3 rounding
edge, the window jumps and the amplitude jumps with it. Hold the anchor and the amplitudes converge at first to second order.
**P4 (AMBER, not measured):** the peak of seq(f) is flat-topped, so an error ε in P moves the argmax by about √ε. A P that settles at order
p gives a peak position that settles at order p/2 at best, and any last-bit wobble in P is amplified. That would explain why the tolerance
didn't matter.
**Gate cost:** the new line 4ai adds 5 m 46 s (24 known-bads × 2 steps, 2 cores). The full gate now runs ≈ 15 min. check_fast is unchanged.

**CI (appended):** run 50057626106 (0244fd6) PASS, jobs A and B, with the new line 4ai · ci_watch PASS · machines 0 disagree.
