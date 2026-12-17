# Calls · analytical cubit · v0+26 · 2026-12-16 (appended; v0 to v0+25b untouched)

## Rec 1 · the tie rule's numbers as data, and the 8 unreached verdicts
The tie rule (`floor.compare`, v0+21's local `tie`) returns a **TieVerdict**: a string subclass that compares exactly like "LIT"/"TIE"/"DEAD"
but carries ΔP and the floor. The instrument reads them, so a `t == "LIT"` verdict gets slack = | |ΔP| − floor |. The 8 unreached
verdicts (v0+1 B4…B4d, v0+4b M6, v0+6b H1b/H2b, the probe's Z2) are routed through a `verdict(tag, cond, …)` helper that prints the same
"TAG SCORED LIT/DEAD" line, with the comparison written inside the call. Verdict lines must not change.
| id | call | scored by |
|----|------|-----------|
| T1 | The gate's 221 verdict lines are unchanged by both edits | gate |
| T2 | All 8 previously unreached verdicts are now reached by the instrument | margins |
| T3 | At least 8 of the 16 categorical verdicts become numeric (they come from the tie rule); the rest stay categorical and are named | margins |
| T4 | Every tie-rule verdict that chose the default (v0+16 X2, W2; v0+17 K4; v0+21 C1, C2) is certified by the four-way margin of Rec 3 | margins, REFINE 1 vs 8 |
| T5 | KNOWN-BAD: a TieVerdict compared with "LIT" must still equal "LIT" (no behaviour change), and the instrument must read its ΔP | must make noise |

## Rec 2 · the ten named verdicts at REFINE 16
Only the ten held-uncertified verdicts' scorers (v0+1, v0+6, v0+14, v0+16, v0+18, v0+19, v0+21b) at REFINE 16, compared with REFINE 8 and 1.
For each: **converging** if its operands move at least 2× less from 8 → 16 than from 1 → 8; **noisy** otherwise.
| id | call | scored by |
|----|------|-----------|
| R1 | At least 6 of the 10 are converging | REFINE 16 |
| R2 | v0+21b S2 and S3 (kernel spreads at 1e-12 … 1e-15) are noisy: their operands are last-bit differences, which a step doesn't steer | REFINE 16 |
| R3 | v0+14 A1 and v0+16 W3 (fold- and ripple-fit-driven) are converging | REFINE 16 |

## Rec 3 · Lean: the tie rule's margin splits four ways
| id | call | scored by |
|----|------|-----------|
| L98 | If ΔP − (A_a + A_b) ≥ m and ΔP, A_a, A_b each move by less than m/4, then ΔP′ > A_a′ + A_b′ (three moves together stay under 3m/4 < m) | omega |
| L99 | The bound is tight in the right sense: moves of m/3 each can use the whole margin (ΔP − m/3 = floor + 2m/3 with m = 3: slack exactly 0) | decide |
| L100 | KNOWN-BAD (KnownBad27): "moves under m/2 each suffice" (m = 4, moves of 1.9 each in units of 0.1: 40 − 19 − 19 − 19 > 0 is false), and "ΔP alone moving by m/2 can't flip it when the floors also move by m/2" (40 − 20 − 20 > 0 false). Both FALSE | exactly 2 errors |

---
## Scores (appended after the runs; the calls above are unedited)
| id | verdict | what happened |
|----|---------|---------------|
| T1 | **LIT** | gate PASS, 221 verdict lines identical (checked again after the final edits) |
| T2 | **LIT** | 8 of 8 reached. B4, B4b, B4c, B4d, M6, H1b, H2b certified (REFINE 1 vs 8; v0+6b took 537 s at 8×); Z2 (the probe's own known-bad) held-uncertified |
| T3 | **LIT** | 14 of 16 now numeric: 12 through the tie rule's carried numbers (v0+14 A6 F1 F2 F3, v0+15 S2 S7 G2, v0+16 X2, v0+17 K4, v0+21 C1 C2 C9 — C9 compares a whole list of tie verdicts, now read one by one); 2 through a new guard rule, a passing None-check or key lookup around a real threshold (v0 A2, v0+5 T1). Still categorical: v0 A8 (a known-bad that is only None-checks; nothing to measure) and v0+16 W2 (an argmax choice, `best in (1.5, 2)`, not a comparison) |
| T4 | **DEAD** | 4 of 5 default-choosers certified by the four-way margin (X2, K4, C1, C2); W2 is not reachable: it picks a winner, it doesn't compare two numbers. Note: C1/C2 shift 0 because v0+21 reads the converged records, which REFINE does not touch |
| T5 | **LIT** | margins self-test PASS with the tie-verdict known-bad included |
| R1 | **LIT** | 10 of 10 converging by the rule as called (8→16 move ≤ ½ of 1→8 move) |
| R2 | **DEAD** | S2 ratio 0.473, S3 0.464: both just under ½, so "converging" by the called rule. But see the flag below: the ½ rule was too loose |
| R3 | **LIT** | A1 ratio 0.109, W3 0.006 |
| L98 | **LIT** | proved, with two findings the linter forced: only the HARMFUL direction of each move needs bounding (ΔP down, floors up), and then 0 ≤ m must be stated; the call's two-sided bounds had implied m > 0 silently. Two-sided form kept as a corollary (tie_stands_abs) |
| L99 | **LIT** | 3 − 1 − 1 − 1 = 0: m/3 each is the edge |
| L100 | **LIT** | KnownBad27: 2 errors, 2 by decide |

**Flag on R1/R2 (appended):** going from REFINE 1 to 8 shrinks a first-order error by 7/8 of itself; going from 8 to 16 shrinks it by 1/16. So a real first-order step error moves 8→16 about 0.07× its 1→8 move, and a second-order one about 0.012×. The called ½ threshold lets almost anything through. With the order-aware threshold (ratio ≤ 0.125): B7b 0.012, H3 0.005, A1 0.109, W3 0.006, E7 0.030, A2 0.046 behave like step error (6); W1 0.132, D2 0.295, S2 0.473, S3 0.464 do not (4). S2 and S3 behave like rounding noise, which is what R2 called in words, but the number rule it came with said otherwise.
**Also:** 7 of the 10 are certified by the 8→16 step alone (2·move ≤ slack at REFINE 8). Not certified: B7b (slack 1e-9, a fixed threshold, move 1.5e-8), W1 (slack 3.6e-9, move 6.1e-8), S2 (slack 1.3e-12, move 7.2e-12).
**Also:** v0+15 S7 is certified by the two-input margin (2·shift ≤ slack) but not by the four-way one (4·max move < slack). Both are sufficient conditions, neither is necessary, and here they disagree.

**CI (appended):** run 49948205741 (cd8cb3a) PASS, jobs A and B · ci_watch PASS (2 runs since 49939589742, 0 unacknowledged) · machines: 4 CPU models under both pins, 0 disagree.
