# Calls · analytical cubit · v0+30 · 2026-12-17 (appended; v0 to v0+29b untouched)

## Rec 1 · amplitude windows at stated points (appended code, not an edit)
New scorer `tests/run_calls_v30.py`: re-scores v0+14 A1 A4 A6 and v0+15 S1 S5 S6 with every amplitude window started at a STATED point.
The points are written in the file as constants: the 1× vertex rounded to 1e-3, the same as records/anchor-probe-v0p29-anchors.json,
plus soft T_R 6.36 (S5) at 12.508. The new verdicts are A1s A4s A6s S1s S5s S6s. v0+14 and v0+15 are unchanged.
| id | call | scored by |
|----|------|-----------|
| W1 | At 1× every new verdict gives the same answer as its original (same window, same fit) | gate |
| W2 | With stated windows, all 6 settle (order ≥ 0.8 from 8×→16×→32×), S5 included | orders |
| W3 | None of the 6 verdicts changes its answer at 8×, 16× or 32× | verdict lines |
| W4 | v0+5 S1 (a leak slope, no window): its growth is round-off ACCUMULATION, not step error. At 64× its move grows again, by ≥ 1.4× (round-off grows at least like √N) | REFINE 64 |
| W5 | KNOWN-BAD: the new scorer's A4s (a known-bad) is found by gate line 4ai and holds at 16× | 4ai |

## Rec 2 · P4's flat top
Fit a parabola to P on 21 points around the peak at each step: height H, curvature c, position f*. Two readings:
(a) the √ rule: position moves ≈ √(ΔH / c); (b) the slope rule: a smooth error e(f) moves the peak by e′(f*)/(2c).
| id | call | scored by |
|----|------|-----------|
| F1 | The parabola-fit position settles (order ≥ 0.8) while Brent's search did not | P4 probe |
| F2 | The √ rule over-predicts the measured moves by ≥ 10× (it applies to a search stopping on height, not to a smooth error) | P4 probe |
| F3 | The slope rule predicts Brent's measured moves within a factor of 3 | P4 probe |

## Rec 3 · Lean: rounding has no convergence order
Integer model: grid 2m units, round(x) = ⌊(x + m)/(2m)⌋·2m.
| id | call | scored by |
|----|------|-----------|
| L110 | For every m > 0 and k: x = 2mk + m − 1 and x + 1 round to 2mk and 2m(k+1). A move of 1 unit, 1/(2m) of the grid, jumps a whole grid step | Nat lemmas, no decide |
| L111 | So for every N there are two points 1/N of a grid step apart whose roundings differ by a full grid step | from L110 |
| L112 | KNOWN-BAD (KnownBad31): "|x − y| ≤ 1 ⇒ |round x − round y| ≤ 1" and "rounding keeps shrinking moves shrinking" (1492, 1504, 1498, 1501 round to 1000, 2000, 1000, 2000). Both FALSE | exactly 2 errors |

---
## Scores (appended after the runs; the calls above are unedited)
| id | verdict | what happened |
|----|---------|---------------|
| W1 | **LIT** | at 1× the six give their originals' answers: A1s DEAD, A4s PASS, A6s LIT, S1s DEAD, S5s LIT, S6s LIT; gate 228 lines = 222 + these 6 |
| W2 | **LIT** | orders from 8×→16×→32×: A1s 2.02, A4s 1.71, A6s 1.46, S1s 0.88, S5s 4.39, S6s 2.00; all settled, none turned |
| W3 | **LIT** | every answer is the same at 1×, 8×, 16×, 32× |
| W4 | **LIT** | v0+5 S1 moves 2.41e-9, 7.38e-9, 1.66e-8 (16×→32×→64×): ×3.07 then ×2.25, every move the same direction (0.2156203356 → …338 → …345 → …362). Growth ∝ step count fits a biased round-off per step better than a random walk (×1.4). The cause is AMBER |
| W5 | **LIT** | 4ai found 25 known-bads in 18 scorers (A4s new); A4s PASS at 1× and 16× |
| F1 | **LIT** | parabola at 25.4154 ± 0.05: positions 25.415388068, …384292, …384247, …384236, …384233 (1× → 64×); orders 2.02, 1.87 |
| F2 | **LIT** | √(ΔH/c) predicts 6.5e-3, 1.2e-3, 1.4e-3, 8.3e-4; measured parabola moves are 3.8e-6 … 3.1e-9: over-predicts by ≥ 1700× |
| F3 | **DEAD** | the slope rule matches the PARABOLA moves (3.78e-6 vs 3.78e-6 … 3.00e-9 vs 3.05e-9) but not Brent's (1.0e-5, 1.9e-5, 7.0e-6) ~~> 042 |
| L110 | **LIT** | RoundJump.below, above, jump: Nat lemmas, no decide |
| L111 | **LIT** | RoundJump.no_order; vertex_case (13.0885 ↦ 13.089, 13.0884 ↦ 13.088) by decide |
| L112 | **LIT** | KnownBad31: 2 errors, 2 by decide |

**Appended reading of Rec 2:** your flat-top guess was right, and the √ was right too, but with ε = machine epsilon, not the step's height
error. Curvature c = 6.3e-6, so over ±1e-5 in f, P changes by 6e-16 (≈ 1 ulp of a number near 1). A search that compares P values can't
place the peak more finely than √(ε/c) ≈ 5.9e-6, and Brent's wandering (3e-6 … 2e-5, larger with a tighter xatol, which then samples the
flat band more) sits right on that floor. A parabola fitted across ±0.05 doesn't compare neighbours; it settles at order 2.
**Gate cost:** ≈ 16 min (the new scorer, plus its pair in 4ai).

**CI (appended):** run 50065114815 (3bb82a5) PASS, jobs A and B · ci_watch PASS · machines 0 disagree.
