# Calls · analytical cubit · v0+27 · 2026-12-16 (appended; v0 to v0+26b untouched)

## Rec 1 · W2 as a comparison
W2 is "the best p by the tie rule is 1.5 or 2". The best p is picked by a chain of tie-rule comparisons (1.5 → 2 → 3 → 4, the
challenger replaces the holder on LIT). The pick will carry the chain it came from: every TieVerdict that decided it, including
best vs runner-up. If no comparison in the chain changes, the pick can't change, so W2's slack is the smallest slack in its chain.
| id | call | scored by |
|----|------|-----------|
| P1 | W2's printed line and the gate's 221 lines are unchanged | gate |
| P2 | W2 becomes numeric, with 3 tie records (the chain) | margins |
| P3 | W2 is certified four-way at REFINE 1 vs 8; its tightest link is best vs runner-up (p 2 vs p 3: ΔP ≈ 1.8e-5) | margins |
| P4 | KNOWN-BAD: a pick compared in a set must still behave as the plain number (3 in (1.5, 2) is False; f"{pick}" prints "3") | must make noise |

## Rec 2 · order-aware status, and REFINE 32
`margins.py --converge D1 D8 D16 [D32]`: ratio = move(8→16)/move(1→8); **step-like** if ≤ 1/8, **noise-like** otherwise. With D32, the
observed order p = log₂(move(8→16)/move(16→32)), since 8→16 and 16→32 are both one halving.
| id | call | scored by |
|----|------|-----------|
| C1 | The self-test separates a synthetic first-order sequence (step-like, p ≈ 1) from a synthetic noise sequence (noise-like) | self-test |
| C2 | KNOWN-BAD: noise that happens to shrink once (moves 1, 0.4, 0.5) must NOT get p ≥ 1 | must make noise |
| C3 | At REFINE 32, W1 and D2 settle: observed order ≥ 0.8 | REFINE 32 |
| C4 | At REFINE 32, S2 and S3 don't settle: observed order < 0.5 (last-bit noise) | REFINE 32 |

## Rec 3 · Lean: the ratio bound
With u = 2^−p, the 1→8 move is e(1 − u³) and the 8→16 move is e(u³ − u⁴), so the ratio is u³(1 − u)/(1 − u³) = u³/(1 + u + u²).
In integers, u = a/b: ratio ≤ 1/14 ⟺ 14a³ ≤ b³ + ab² + a²b.
| id | call | scored by |
|----|------|-----------|
| L101 | For 2a ≤ b (order p ≥ 1), 14a³ ≤ b³ + ab² + a²b, with equality at b = 2a | Lean, no decide |
| L102 | The ratio grows with u: a lower order gives a larger ratio (checked at a grid) | decide |
| L103 | KNOWN-BAD (KnownBad28): "a ratio under ½ means order ≥ 1" (u = 9/10: ratio 729/2710 < ½ but 2·9 > 10) and "order exactly 1 gives a ratio strictly under 1/14" (8 + 4 + 2 = 14, not more). Both FALSE | exactly 2 errors |

---
## Scores (appended after the runs; the calls above are unedited)
| id | verdict | what happened |
|----|---------|---------------|
| P1 | **LIT** | gate PASS, 221 verdict lines identical; W2 still prints "best p by the tie rule: 3" |
| P2 | **LIT** | W2 numeric: 3 tie records (1.5→2 LIT, 2→3 LIT, 3→4 not) plus the membership test as structure |
| P3 | **DEAD** | best vs runner-up IS the tightest link (p 2 vs p 3: ΔP 1.82e-5, floor 9.8e-7, slack 1.72e-5), but the global four-way test fails: the p 3 vs p 4 link moved 4.9e-5 at 8×. That move WIDENED its gap (ΔP −7.2e-5 → −1.2e-4); only its floor rose (7.9e-6). Certified only once each link is tested on its own, one-sided, as L98 actually states → status "certified-per-link" ~~> 037 |
| P4 | **LIT** | self-test: 3 in (1.5, 2) is False, f"{pick}" is "3", json is 3, and the chain is read |
| C1 | **LIT** | synthetic first order: step-like, order 1.000 |
| C2 | **LIT** | moves 1, 0.4, 0.5: noise-like, not settled |
| C3 | **LIT** | W1 order 4.61, D2 order 3.02 (8×→16×→32×) |
| C4 | **DEAD** | S2 order 1.18, S3 order 1.40: they DO settle. Spreads 1.6e-11 → 7.2e-12 → 3.2e-12 shrink with the step, so this isn't last-bit noise ~~> 038 |
| L101 | **LIT** | ratio_le: 2a ≤ b ⇒ 14a³ ≤ b³ + ab² + a²b (each term bounded at b = 2a: 8 + 4 + 2); ratio_eq: equality at b = 2a |
| L102 | **LIT** | ratio_mono on b ≤ 12 by decide |
| L103 | **LIT** | KnownBad28: 2 errors, 2 by decide |

**Appended finding (the one the user's Rec 2 rule couldn't see):** by the 1×→8× ratio, W1, D2, S2, S3 read noise-like, and A2 reads step-like.
By the order from three successive halvings (8×→16×→32×), all four noise-like ones settle (orders 4.61, 3.02, 1.18, 1.40), and A2 does
NOT (order 0.71). The ratio rule assumes 1× is already in the asymptotic range. For these verdicts it isn't: the 1×→8× move is
pre-asymptotic, so the ratio misreads them both ways. The ratio is a screen. The order from consecutive halvings is the test.
**Also:** with the one-sided per-link test, v0+15 S7 (two-input yes, four-way no, last turn's dissent) passes four-way too. Of all 13 tie
verdicts, 13 now stand, link by link.

**CI (appended):** run 49954347200 (7a11c21) PASS, jobs A and B · ci_watch PASS · machines under both pins, 0 disagree.
