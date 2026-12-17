# Calls · analytical cubit · v0+31 · 2026-12-17 (appended; v0 to v0+30b untouched)

## Rec 1 · peak positions by a parabola at stated windows
New scorer `tests/run_calls_v31.py`: P1p P2p P3p P4p re-score v0+11 P1–P4 with every peak position read as the vertex of a parabola
fitted to 21 points across a STATED window (centre ± 0.05). The centres are the 1× Brent peaks rounded to 1e-4, written in the file:
both 25.3094, hum 19.1286, push 6.3906, plain 25.4154. v0+11 is unchanged.
| id | call | scored by |
|----|------|-----------|
| B1 | At 1× each new verdict gives its original's answer (P1p DEAD, P2p LIT, P3p LIT, P4p PASS) | gate |
| B2 | All four settle by the order label (≥ 0.8 from 8×→16×→32×), where the originals' P1–P3 were labelled settled 3, slow/turned 0 and P4 not converging | orders |
| B3 | Every parabola's residual is ≤ 1e-11, so the window sees curvature, not rounding (residual/depth ≤ 1e-3) | scorer print |
| B4 | KNOWN-BAD P4p: the plain 2x2 peak (α = 1) must still miss the five-level peak by > 2 | 4ai at 1× and 16× |

## Rec 2 · v5 S1 in extended precision
`tests/v5s1_extended_v0p31.py`: the same S1 computation with the state and the step propagator in long double (exp(−iHh) by a
Taylor series, scaling-and-squaring), H itself still built in double. Run at 8×, 16× and 32×.
| id | call | scored by |
|----|------|-----------|
| X1 | At 8× the long-double S1 operand agrees with double to ≤ 1e-8 (same physics) | the run |
| X2 | In long double the 16×→32× move is ≥ 100× smaller than in double (7.4e-9): the drift is round-off | the run |
| X3 | KNOWN-BAD: the Taylor propagator must reproduce eigh's step in double to 1e-14 on a test H, and be unitary to 1e-18 in long double | self-check in the script |

## Rec 3 · Lean: the three-point vertex is linear in the data
Three points at −1, 0, +1 (spacing 1): vertex x* = (y₋ − y₊) / (2(y₋ − 2y₀ + y₊)). With the curvature D = y₋ − 2y₀ + y₊ fixed, x* is linear in
(y₋ − y₊): a change δ in each value moves the numerator by at most 2δ, so the vertex by at most 2δ/(2|D|) = δ/|D|.
| id | call | scored by |
|----|------|-----------|
| L113 | Integer form: with 2·x*·D = y₋ − y₊ and the same D, |2·Δx*·D| ≤ 2δ when each y moves by at most δ | omega |
| L114 | The sensitivity 1/|D| is reached: moving y₋ up and y₊ down by δ moves the vertex by exactly δ/|D| | decide on a case |
| L115 | KNOWN-BAD (KnownBad32): "the vertex moves no more than the data does" (D = 1, δ = 1 moves it by 1… with D = 1/4 it moves 4×: in integers 2·Δx*·D = 2 with D = 1 gives Δx* = 1 > … ) and "the vertex never moves when the peak height is unchanged". Both FALSE | exactly 2 errors |

**L115 restated before any run (appended; the line above was garbled):** in units where the window spacing is 1 and the curvature is D,
KnownBad32 claims (a) "a data change of δ moves the vertex by at most δ": FALSE for D = 1 with y₋ +1, y₊ −1, since the numerator moves 2 and
2·Δx*·D = 2 gives Δx* = 1 = δ only when D = 1; with D small the vertex moves δ/|D| > δ. Concrete: points (0, 1, 0) → D = −2 vs a flatter
(0, 0, 0)+…; the Lean file states it on integers with D = −1 and a move of 1 giving 2·Δx*·D = 2, i.e. |Δx*| = 1 for |δ| = 1, and with the
curvature halved the move doubles. (b) "the vertex never moves when the peak height is unchanged": FALSE (a tilt moves it with no height change at the vertex to first order).

---
## Scores (appended after the runs; the calls above are unedited)
| id | verdict | what happened |
|----|---------|---------------|
| B1 | **LIT** | 1×: P1p DEAD, P2p LIT, P3p LIT, P4p PASS, the originals' answers; gate 232 lines = 228 + these 4 |
| B2 | **LIT** | P1p 1.92 · P2p 1.20 (turned) · P3p 2.04 · P4p 2.00, all settled. (The call's aside about the originals was wrong in detail: v0+28 labelled P1–P3 settled but all three turned, and P4 not converging.) |
| B3 | **LIT** | residuals 2.9e-13, 2.4e-13, 4.9e-14, 2.9e-13 against a window depth of 1.6e-8 (ratio ≤ 1.8e-5) at 1× and at 32× |
| B4 | **LIT** | P4p misses the five-level peak by 3.34; PASS at 1× and 16× in 4ai (26 known-bads, 19 scorers) |
| X1 | **LIT** | at 8×: long double 0.2156203319, double 0.2156203356; differ 3.7e-9 |
| X2 | **DEAD** | long double moves 1.49e-9 (8×→16×), 3.62e-10 (16×→32×): 20× under double's 7.4e-9, not 100×. They shrink ×4.1 per halving (order 2.04): real step error, which no precision removes ~~> 043 |
| X3 | **DEAD** | Taylor vs eigh in double 4.4e-16 (≤ 1e-14 ✓); unitarity in long double 1.1e-18 vs the called 1e-18 (80-bit eps 1.08e-19) ~~> 044; bar 1e-17 recorded in the script |
| L113 | **LIT** | Vertex3.moves_le, moves_le_div (omega, Int.natAbs_mul) |
| L114 | **LIT** | Vertex3.reached by decide |
| L115 | **LIT** | KnownBad32: 2 errors, 2 by decide |

**Appended reading of Rec 2:** your round-off guess holds. Double minus long double is 3.7e-9, 7.6e-9, 1.5e-8 at 8×, 16×, 32×: it doubles
each time the steps double (∝ N, biased, not a √N random walk). Under it, the long-double value converges at order 2.04. The 64× double
value (0.2156203620) carries the largest gap of all. Note: long double here is the 80-bit x87 format, about 3 more digits than double, not quad.
**Gate cost:** ≈ 17 min.

**CI (appended):** run 50075956832 (adbb90f) PASS, jobs A (19 min) and B (31 min) · ci_watch PASS · machines 0 disagree.
