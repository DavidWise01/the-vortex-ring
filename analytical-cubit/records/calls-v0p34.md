# Calls · analytical cubit · v0+34 · 2026-12-17 (appended; v0 to v0+33b untouched)

## Rec 1 · a drift-bound screen over every verdict (no long double)
Bound for one verdict at step multiple R: B(R) = k · ε · N(R) · scale.
- ε = 1.11e-16 (double; 1.08e-19 for the long-double S1x); scale = max(|value|, |bar|, 1) (amplitudes are normalised to 1).
- N(R) = an UPPER bound on the scorer's step count: its 1× run time ÷ 2 µs (no step costs less), times R.
- k = a calibration factor, the smallest power of ten that covers both drifts actually measured (v0+5 S1 1.53e-8, v0+7 P1 2.18e-12 at 32×).
- At risk at R if B(R) ≥ slack (|value − bar| of the binding comparison). A **zero check** is a verdict whose value is under its bar and whose bar is ≤ 1e-6.
Over every live numeric verdict in the 1× records (v0+25 for all scorers; v0+26 where the instrument changed; v0+30, 31, 33 for the new ones).
| id | call | scored by |
|----|------|-----------|
| Z1 | KNOWN-BAD: with k = 1 the bound must FAIL to cover v0+5 S1 (raw ≈ 1.1e-8 < 1.53e-8: a slope of logs amplifies); with the chosen k it covers both | calibration |
| Z2 | At 1× (the gate's setting) every verdict the bound flags is a zero check | screen |
| Z3 | The five zero checks measured in long double last turn (moved ≤ 9e-15) are all flagged at 1×: the bound is loose by ≥ 1e3 on zero checks | screen vs v0+33 |
| Z4 | Flagged and not cleared by measurement at 1×: ≤ 5 verdicts, listed by name | screen |
| Z5 | `scripts/drift_screen.py --check` recomputes the stored table in the gate (line 4an) and its --self-test fails on an uncovered drift and on a planted at-risk row | gate |

## Rec 2 · stakes in superseded.json
Each entry gets `kind`: "round-off" (replaced because drift wins) or "method" (replaced because the method was wrong: rounded window,
peak search). Round-off entries carry `stake`. Gate check: every entry has a kind; every round-off entry has a stake > 0.1.
| id | call | scored by |
|----|------|-----------|
| R1 | 11 entries: 10 method, 1 round-off (v0+5 S1 → S1x, stake 42.3); check PASS | superseded.py |
| R2 | KNOWN-BAD: a round-off entry with stake 0.05, one with no stake, and one with no kind must each FAIL | --self-test |

## Rec 3 · Lean: the two errors together must stay under the slack
Value v₀ with v₀ − bar ≥ s > 0; stepping error e₁ and drift e₂.
| id | call | scored by |
|----|------|-----------|
| L122 | |e₁| + |e₂| < s ⇒ (v₀ + e₁ + e₂) − bar > 0 | omega |
| L123 | the bound is tight: |e₁| + |e₂| = s can land exactly on the bar (no longer strictly above) | decide |
| L124 | KNOWN-BAD (KnownBad35): "each error alone under the slack suffices" (s = 10, e₁ = e₂ = −6 lands at −2) and "the SIGNED sum under the slack suffices" (e₁ = −15, e₂ = 0: e₁ + e₂ = −15 < 10, lands at −5). Both FALSE | exactly 2 errors |

---
## Scores (appended after the runs; the calls above are unedited)
| id | verdict | what happened |
|----|---------|---------------|
| Z1 | **LIT** | k = 1: bound for v0+5 S1 at 32× ≈ 1.06e-8 < measured 1.53e-8, FAIL as called; k = 10 covers both (v0+7 P1: bound ≈ 1.2e-7 ≥ 2.18e-12) |
| Z2 | **DEAD** | 18 flagged at 1×: 15 zero checks + 3 exact (v0 A5 = 1.0 vs 1.0; v0+4 F5 = 1.0 vs 1.0, an input-parameter comparison; v0+5 T1 = integer 6 vs 6) ~~> 047 |
| Z3 | **LIT** | all five long-double-measured zero checks from v0+33 are among the 18 |
| Z4 | **DEAD** | after measuring v0+4, 5, 7 in long double at 1× (F5, S4, T1, E1, E4 unchanged or → 0): 10 cleared, 8 open: v0 A1 A2 A4 A5 A6, v0+21b S2 S3, v0+9 instrument, all in scorers that don't use the five-level stepper ~~> 048 |
| Z5 | **LIT** | gate line 4an: DRIFT SCREEN PASS (recomputed = stored) and its self-test catches an uncovered drift, an absurd drift and a planted at-risk zero check |
| R1 | **LIT** | SUPERSEDED: 11 retired: 10 method, 1 round-off (stake 42.3) |
| R2 | **LIT** | self-test: stake 0.05, no stake, no kind each FAIL; stake 42.3 passes |
| L122 | **LIT** | TwoErrors.holds, holds_below (omega) |
| L123 | **LIT** | TwoErrors.tight (decide) |
| L124 | **LIT** | KnownBad35: 2 errors, 2 by decide |

**Appended reading of Rec 1:** the bound covers the whole record (201 live numeric verdicts) without long double and clears 183 of them on
its own. It's loose by 1e6 or more on zero checks (it flags v0+6 H4 at 2.5e-8 against a measured change of 1.5e-28 → 0), so only a
measurement can clear those. The 8 left open need a precision test of their own: they don't step through sim/dot5.py.
**Gate cost:** 705 s.

**CI (appended):** run 50116302762 (11afac3) PASS, jobs A and B · ci_watch PASS · machines 0 disagree.
