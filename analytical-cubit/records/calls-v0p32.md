# Calls · analytical cubit · v0+32 · 2026-12-17 (appended; v0 to v0+31b untouched)

## Cost first
Five-level scorers (they step a 5×5 state with `dot5.step`): v0+1, 2, 3, 3b, 3c, 4, 4b, 5, 6, 7, 8. v0+4b is Monte Carlo with no step
(unmoved in v0+28). v0+5 S1 was done last turn. The cheapest three left, by their 32× double run time: v0+3 (84 s), v0+4 (126 s),
v0+7 (159 s). Long double costs ≈ 5× per step, so 16× + 32× for all three ≈ 45 min of compute, run on both cores at once.
Method: a switch `CUBIT_LD=1` in sim/dot5.py makes `step` use the long-double Taylor propagator from v0+31 (default off: nothing changes),
then tests/margins.py records every verdict's operands. gap(R) = |double − long double| per verdict; **grows with N** if gap(32)/gap(16) ≥ 1.5
and gap(32) > 1e-13.
| id | call | scored by |
|----|------|-----------|
| D1 | With CUBIT_LD unset, the gate's verdict lines and records are unchanged (the switch is inert) | gate |
| D2 | At least one verdict in v0+3, v0+4, v0+7 has a gap that grows with N | margins in double vs long double |
| D3 | Every flagged verdict is a leak or a small P difference (operand < 1e-3), none a fold or a peak position | the flag list |
| D4 | No verdict flips between double and long double at 16× or 32× | verdict lines |
| D5 | KNOWN-BAD: a synthetic gap that grows (1e-10 → 2e-10) must be flagged; a constant gap (1e-10 → 1e-10) must not | self-test |

## Rec 2 · superseded, append-only
`records/superseded.json` maps 10 old verdicts to their replacements: v0+14 A1 A4 A6 → v0+30 A1s A4s A6s; v0+15 S1 S5 S6 → S1s S5s S6s;
v0+11 P1–P4 → v0+31 P1p–P4p. Old lines stay printed. `scripts/superseded.py --check` (gate line 4al) fails if either side of any entry
isn't a verdict its scorer prints; margins.py --orders marks superseded rows and leaves them out of its counts; the page counts live verdicts.
| id | call | scored by |
|----|------|-----------|
| U1 | Live verdicts = 232 − 10 = 222 | superseded.py |
| U2 | KNOWN-BAD: an entry naming a tag that no scorer prints must FAIL the check; so must a replacement that is itself superseded (a chain) | --self-test |
| U3 | The order labels over 1/8/16/32× (v0+28's set plus v0+30/31's scorers) leave out exactly the 10 old rows | orders |

## Rec 3 · Lean: one-direction round-off adds up to N·ε
| id | call | scored by |
|----|------|-----------|
| L116 | For a list of N errors each in [0, ε]: 0 ≤ sum ≤ N·ε (induction on the list) | Lean, no decide |
| L117 | The bound is reached: N copies of ε sum to N·ε (induction on N) | Lean |
| L118 | KNOWN-BAD (KnownBad33): "the total stays within √N·ε" (4 errors of 1 sum to 4 > 2) and "for every N, (Nε)² ≤ N·ε²" (false from N = 2). Both FALSE | exactly 2 errors |

---
## Scores (appended after the runs; the calls above are unedited)
| id | verdict | what happened |
|----|---------|---------------|
| D1 | **LIT** | gate PASS with CUBIT_LD unset; 232 verdict lines identical; REPORT: no number moved |
| D2 | **LIT** | v0+7 P1 (and P1-instrument): gap 1.07e-12 → 2.18e-12, ×2.04 per doubling. 24 numeric verdicts compared; v0+3 R2 grows ×1.78 but stays at 2e-15 (under the 1e-13 floor) |
| D3 | **DEAD** | the flagged operand is a swap probability, 0.99967, not a leak ~~> 045. Its gap is 1/740 of its 16×→32× step move (1.6e-9) and 1/9000 of its slack (0.0197); v0+5 S1's was 42× its step move |
| D4 | **LIT** | every verdict line of v0+3, v0+4, v0+7 is the same in double and long double at 16× and 32×; no sub-comparison differs |
| D5 | **LIT** | self-test: 1e-10 → 2e-10 flagged; constant, tiny (1e-15) and from-zero not |
| U1 | **LIT** | SUPERSEDED: 10 retired, 232 lines, 222 live |
| U2 | **LIT** | self-test: a bogus tag and a chain both FAIL |
| U3 | **LIT** | orders over 1/8/16/32×: exactly the 10 old rows marked and left out; live labels settled 60 · slow 4 · not converging 1 · at rounding 3 · unmoved 65 |
| L116 | **LIT** | OneWay.sum_le by induction on the list |
| L117 | **LIT** | OneWay.reached by induction on N; alternating (decide) for contrast |
| L118 | **LIT** | KnownBad33: 2 errors, 2 by decide |

**Appended reading of Rec 1:** one-way round-off appears wherever a number is built from many steps, whatever its size. Whether it matters
is set by the ratio gap ÷ step move: 42 for v0+5 S1 (the signal is a slope of leaks ~5e-7, so round-off competes), 0.0014 for v0+7 P1.
Not run: v0+1, 2, 3b, 3c, 6, 8 (≈ 5× their ≈ 40 min at 32× in double).
**Gate cost:** ≈ 18 min.

**CI (appended):** run 50091844988 (333e2c2) PASS, jobs A (32 min) and B (14 min) · ci_watch PASS · machines 0 disagree.
