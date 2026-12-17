# Calls · analytical cubit · v0+28 · 2026-12-16 (appended; v0 to v0+27b untouched)

## Cost first (spend tracking)
A full re-run of every scorer took ≈ 49 min at 8×. At 16× and 32× that is ≈ 100 + 200 min: not worth it this turn. Nine scorers carry
80% of that cost (v0+1, v0+2, v0+3c, v0+6, v0+6b, v0+8, v0+9, v0+10, v0+13). The plan: every scorer under 60 s at 8× (18 scorers)
at 16× and 32×, plus v0+1 (it holds B7b). The other eight are named as **not covered**. v0+19 alone at 64× for Rec 1.

## Rec 1 · A2 at 64×
| id | call | scored by |
|----|------|-----------|
| A1 | A2's order from 16×→32×→64× is ≥ 0.8: it was still pre-asymptotic at 32×, not slower than first order | REFINE 64 |
| A2 | A2's verdict line (DEAD, slope −3.85 vs A1's fits) is unchanged at 64× | REFINE 64 |

## Rec 2 · the order as the main label
`margins.py --orders`: for every numeric verdict in the covered scorers, the order from 8×→16×→32× becomes the label: **settled**
(order ≥ 0.8), **slow** (0 < order < 0.8), **not converging** (order ≤ 0: the move grew), **unmoved** (both moves 0: the step isn't an
input), **at rounding** (both moves < 1e-14 abs). The 1×→8× ratio stays beside it as a first look.
| id | call | scored by |
|----|------|-----------|
| K1 | At least 70% of the covered numeric verdicts that move are settled | orders |
| K2 | At least 10 covered verdicts are unmoved (they read converged records, or a Monte Carlo with no step) | orders |
| K3 | The ratio first look and the order label disagree on at least 20% of moving rows | orders |
| K4 | KNOWN-BAD: synthetic order 2 → settled at 2.00; zero moves → unmoved, never settled; a growing move → not converging | self-test |
| K5 | No verdict line flips at 16× or 32× in the covered scorers | verdict lines |

## Rec 3 · Lean: the tournament
A pick made by a chain of matches (the holder meets each challenger in turn; a win replaces the holder). The matches played depend on
earlier results, so this is an induction, not a single step.
| id | call | scored by |
|----|------|-----------|
| L104 | If every match the ORIGINAL run played has the same result in the perturbed run, the perturbed run plays the same matches and picks the same winner | induction |
| L105 | The two runs also play exactly the same list of matches | induction |
| L106 | KNOWN-BAD (KnownBad29): "the pick stands if the final match stands" and "the pick stands if the first match stands". Both FALSE on three candidates | exactly 2 errors |

---
## Scores (appended after the runs; the calls above are unedited)
| id | verdict | what happened |
|----|---------|---------------|
| A1 | **DEAD** | A2's order from 16×→32×→64× is 0.7996: under 0.8 by 0.0004. Its operand (|slope − (−4.12)|, threshold 0.3) went 0.1068 → 0.2575 → 0.2644 → 0.2686 → **0.2662**: it turned back at 64×. Neither "slower than first order" nor "pre-asymptotic" fits: a value that reverses isn't on a monotone path at all ~~> 039 |
| A2 | **LIT** | A2 still DEAD at 64× (slope −3.85 vs −4.12: 0.266 < 0.3); A3 still LIT |
| K1 | **LIT** | 53 of 65 moving verdicts settled (81.5%) |
| K2 | **LIT** | 65 unmoved (both moves exactly 0): most in v0+12, v0+21, v0+4, v0, v0+20, v0+7 |
| K3 | **LIT** | the 1/8 first look and the order label disagree on 29 of 65 moving rows (44.6%) |
| K4 | **LIT** | self-test: order 2 → settled 2.00; zeros → unmoved; growing → not converging; plus A2's own reversal caught by turned() |
| K5 | **DEAD** | two lines differ at 16× and 32×: v0+15 S0 (the instrument check against old values; expected, same as at 8×) and **the probe's Z2 known-bad goes silent**: its two spreads must both exceed 1e-3; at 16× they are 1.4e-3 / 8.7e-4, at 32× 9.3e-4 / 3.0e-3 ~~> 040 |
| L104 | **LIT** | Tournament.pick_stands, by induction on the challengers |
| L105 | **LIT** | Tournament.played_same; plus w2_pick and w2_played for W2 itself (decide) |
| L106 | **LIT** | KnownBad29: 2 errors, 2 by decide |

**Coverage (appended):** 20 scorers, 133 numeric verdicts. Not covered: v0+2, v0+3c, v0+6, v0+6b, v0+8, v0+9, v0+10, v0+13 (≈ 80% of the run cost).
**Labels:** settled 53 · slow 4 (v0+17 K2 0.26, v0+18 E5 0.68, v0+19 A2 and A3 0.71) · not converging 8 (v0+11 P4, v0+14 A1 A4 A6, v0+15 S1 S5 S6, v0+5 S1) · at rounding 3 · unmoved 65.
**A direction reversal is flagged, not a label:** 9 rows turned between 8×→16× and 16×→32×, and 8 of them still shrink fast (W1 order 4.6).
The first draft made "oscillating" a label, which hid fast alternating convergence; the flag replaced it before the count was recorded.
**Not converging (AMBER reading, not measured):** 7 of the 8 are folds or P values found by an optimizer (v0+14, v0+15, v0+5). An optimizer's
tolerance doesn't shrink with the step, so past some step size the optimizer, not the step, sets the move.

**CI (appended):** run 49966932755 (fc920d2) PASS, jobs A and B · ci_watch PASS · machines 0 disagree.
