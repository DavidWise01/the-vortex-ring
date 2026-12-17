# Calls · analytical cubit · v0+35 · 2026-12-17 (appended; v0 to v0+34b untouched)

## Correction first (CONTINUANCE)
v0+34 said v0+9 is "off the five-level stepper". It isn't: v0+9 execs v0+8's model, which imports sim/dot5.py; my grep looked
only at v0+9's own text. So the long-double switch reaches v0+9's instrument. The other seven are off it: v0 uses sim/dot.py
(closed forms, eigvalsh, a 4x4 matrix exponential); v0+21b's S2/S3 are spreads BETWEEN BLAS kernels.

## Rec 1 · close the eight; cleared if the change is < 1% of the bar
| verdict | second way |
|---|---|
| v0 A1, A2, A4, A5, A6 | the same arithmetic in mpmath at 40 digits (eigensolvers, the 4x4 propagator, the Gauss–Hermite sums), same random draws |
| v0+9 instrument | CUBIT_LD=1 (long double) at 1× |
| v0+21b S2, S3 | the same spreads on a different CPU: the values printed by two CI jobs on different CPU models (long double can't apply: these values ARE round-off between kernels) |
| id | call | scored by |
|----|------|-----------|
| C1 | All five v0 checks change by < 1% of their bars in 40 digits (their double values are ~1e-16 against bars of 1e-12 … 1e-10) | ladder |
| C2 | v0+9 instrument: long double moves p0n by < 1e-11 (1% of 1e-9) | ladder |
| C3 | v0+21b S2, S3: identical digits on two different CPU models in CI | CI logs |
| C4 | All eight close; the screen's open list is empty | drift_screen --check |
| C5 | KNOWN-BAD: the ladder's own check must FAIL a planted change of 2% of a bar | --self-test |

## Rec 2 · an "exact by construction" class
Exact if: slack is exactly 0; or value and bar are both integers; or the value is an integer to within 4 ulp and the bar is within 1e-6
of that integer (a check against 1 or 0 from the other side). Exact verdicts are listed but not flagged.
| id | call | scored by |
|----|------|-----------|
| E1 | v0+4 F5, v0+5 T1 and v0 A5 land in the exact class; flagged at 1× drops 18 → 15 | screen |
| E2 | No zero check lands in the exact class (a value of 1e-16 is not an integer to within 4 ulp of itself) | screen |
| E3 | KNOWN-BAD: a value 1.0 against a bar 0.9 (slack 0.1, an ordinary verdict) must NOT be called exact | --self-test |

## Rec 3 · Lean: covering each covers the maximum
| id | call | scored by |
|----|------|-----------|
| L125 | For a list of (drift, bound) pairs with dᵢ ≤ k·bᵢ for every i: max d ≤ k · max b (induction) | Lean |
| L126 | and the pair holding the largest drift is itself covered (the max is attained by a covered pair) | Lean |
| L127 | KNOWN-BAD (KnownBad36): "a k that covers the average covers every case" (drifts 1, 9; bounds 5, 5; k = 1) and "max d ≤ k·max b means every case is covered" (drifts 9, 1; bounds 1, 9). Both FALSE | exactly 2 errors |

## Scores (appended after the runs; the calls above are unedited)

| call | result | stamp |
|---|---|---|
| C1 | LADDER v0: PASS (6 of 6). Largest change: A4 1.78e-15 against 1% of its bar, 1e-12. A5_tpm and A6 keep ~2e-16 at 40 digits. That is the 60-node quadrature's own error, not round-off, and it is under 1% of the bar too. | LIT |
| C2 | v9 `instrument` p0n: double 0, long double 3.205e-12. Bar 1e-9, so 1% is 1e-11. Moved 0.32% of the bar. Cleared. Every v9 verdict line is the same in both runs. | LIT |
| C3 | pending: needs CI jobs A and B on two CPU models (gate line 4ao prints full-precision spreads). Scored in v0+35b. | — |
| C4 | Not yet: 6 of 8 closed (A1, A2, A4, A6 by the ladder; A5 by the exact class; v9 by long double). Open: v21b S2, S3, until C3 is scored. | AMBER |
| C5 | ladder self-test: the planted 2% change is not cleared, 0.5% is. | LIT |
| E1 | exact = {v0 A5, v4 F5, v5 T1}; flagged at 1× 18 → 15. | LIT |
| E2 | no zero check is in the exact class (self-test, and the 3 exact rows have nonzero values). | LIT |
| E3 | self-test: value 1.0 vs bar 0.9 is not exact. | LIT |
| L125 | `CoverMax.covers_max` compiled with 0 warnings. Axioms are checked by gate line 3b. | LIT* |
| L126 | `CoverMax.max_attained` compiled. | LIT* |
| L127 | KnownBad36: errors=2, by-decide=2 (checked by hand; gate line 2aj pending). | LIT* |

*LIT once the full gate passes; see the GATE line below.

Correction: the drift screen now writes `drift-*-v0p35.json` instead of overwriting v0+34's files. v0+34's records stay as they were, frozen.

GATE v0+35: PASS (233 verdict lines unchanged; 3b: 546 theorems, 0 axioms outside the basics; 2aj errors=2 by-decide=2). L125–L127 LIT* → LIT.

## v0+35b · after CI 50148237179 (dot-gate PASS, jobs A and B)

| call | result | stamp |
|---|---|---|
| C3 | S2 and S3 operands are bit-identical on Xeon Platinum 8370C (job A), Xeon 6975P-C (job B), and this machine's Xeon @ 2.30GHz. Change 0 against 1% of bar (3.2e-16, 1.6e-14). Cleared. | LIT |
| C4 | all eight close: the screen's open list is empty (15 flagged at 1×, 15 cleared; 3 exact). | LIT |

Caveat, recorded and not resolved: OPENBLAS_CORETYPE=Haswell pins the same kernel on every CPU, so bit-identical output is partly by construction. This is a weak second way, as W5 said. A stronger one is in the recommendations.
