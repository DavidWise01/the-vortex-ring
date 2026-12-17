# Calls · analytical cubit · v0+33 · 2026-12-17 (appended; v0 to v0+32b untouched)

## Rec 1 · "does it matter" as a number
tests/ld_gap_v0p32.py gains `stake = gap(32) / step move(16→32, long double)`: the drift against the error it competes with.
**matters** = grows with N AND stake > 0.1. Then a screen for the expensive five-level scorers (v0+1, 2, 3c, 6, 6b, 8) WITHOUT running
them in long double: the largest drift seen at 32× anywhere is 1.5e-8 (v0+5 S1). A drift can only flip a verdict whose slack (|value − bar|
at 1×) is within reach of it, so a verdict is a **candidate** only if its slack < 1e-6 (≥ 60× the largest drift seen).
| id | call | scored by |
|----|------|-----------|
| M1 | Over v0+3, 4, 5, 7, exactly one verdict "matters": v0+5 S1 (stake ≈ 42); v0+7 P1 grows but doesn't (stake ≈ 0.0014) | ld_gap with stake |
| M2 | KNOWN-BAD: a growing gap with stake 0.05 must NOT be flagged "matters"; one with stake 0.5 must | self-test |
| M3 | Among the expensive scorers' numeric verdicts at 1×, 0 are candidates (slack < 1e-6): long double is not worth their cost for the verdicts | screen over v0+25's 1× records |

## Rec 2 · S1x in long double, in the gate
`tests/run_calls_v33.py` recomputes v0+5's S1 leak table with CUBIT_LD=1 set inside the scorer (state and propagator in long double), and
scores S1x with the same rule (|slope − 2| ≤ 0.2 for both designs). superseded.json gains run_calls_v5:S1 → run_calls_v33:S1x.
| id | call | scored by |
|----|------|-----------|
| S1 | S1x gives S1's answer at 1× (DEAD: slope A 2.22) and the two operands agree to ≤ 1e-8 | gate |
| S2 | S1x settles in the live labels: order ≥ 1.5 from 8×→16×→32× (v0+31 measured 2.04 by hand) | orders |
| S3 | live = 233 − 11 = 222; "not converging" in the live labels drops to 0 | superseded.py, orders |
| S4 | The gate stays under 20 min with S1x in it (S1x at 1× in long double ≈ 10 s) | gate wall time |

## Rec 3 · Lean: the best step size
Total error T(N) = a/N² + b·N. In integers, compare 2N²·T: 2a + 2bN³. With a = b·N₀³/2 (the balance 2a/N₀³ = b),
2bN³ + bN₀³ − 3bN₀N² = b(N − N₀)²(2N + N₀) ≥ 0, so T(N) ≥ T(N₀) for every N ≥ 0.
| id | call | scored by |
|----|------|-----------|
| L119 | The polynomial identity and T(N) ≥ T(N₀) for all N, b ≥ 0 (no decide) | Lean |
| L120 | The grid case a = 32, b = 1 (N₀ = 4): 32 + N³ ≥ 6N² for N < 100, with equality only at N = 4 | decide |
| L121 | KNOWN-BAD (KnownBad34): "finer steps always help" (T(5) ≤ T(4) false) and "the best N is where the two errors are EQUAL" (a/N² = bN at N³ = 32 ≈ 3.2; T(3) ≤ T(4) false). Both FALSE | exactly 2 errors |

---
## Scores (appended after the runs; the calls above are unedited)
| id | verdict | what happened |
|----|---------|---------------|
| M1 | **LIT** | v0+5 S1 (double) vs S1x (long double): gap 7.59e-9 → 1.53e-8, step move 3.62e-10, stake 42.3, matters. v0+7 P1: stake 0.0014, grows but doesn't matter. v0+3, v0+4: no growing gap |
| M2 | **LIT** | self-test: stake 0.05 not flagged, 0.5 flagged |
| M3 | **DEAD** | 5 of 44 expensive numeric verdicts have slack < 1e-6: v0+6 H4, H-instrument, v0+2 N7, v0+1 B1, B7b. All zero checks ~~> 046. In long double at 1× they move ≤ 9.0e-15 and no line of v0+1, 2, 6 changes: long double isn't worth those scorers' cost |
| S1 | **LIT** | S1x DEAD like S1; operand 0.21562428873 vs 0.21562428923, differ 5.0e-10 |
| S2 | **LIT** | S1x moves 3.96e-6, 1.49e-9, 3.62e-10; order 2.04, settled |
| S3 | **LIT** | 233 lines, 11 retired, 222 live; live labels: settled 61 · slow 4 · at rounding 3 · unmoved 65 · not converging 0 |
| S4 | **LIT** | gate 710 s with S1x (7 s) in it |
| L119 | **LIT** | BestStep.ident, gap_nonneg, best (cross-multiplied T(N) ≥ T(N₀) with 2a = bN₀³), all without decide |
| L120 | **LIT** | grid and grid_unique (a = 32, b = 1, N < 100) by decide |
| L121 | **LIT** | KnownBad34: 2 errors, 2 by decide |

**Appended note on Rec 3:** the balance 2a/N³ = b is where the step error a/N² is HALF the drift b·N (from the derivative), not equal to it.
Equal errors give N = (a/b)^(1/3), about 3.2 for a = 32, and the nearest grid point 3 is worse than 4.

**CI (appended):** runs 50105448454 (d5639c3) and 50105482471 (55953be) PASS, jobs A and B · ci_watch PASS · machines 0 disagree.
