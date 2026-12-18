# v0+37 calls — written before any run (2026-12-17)

## Flags first
- **S3 is a failed call, not a pass.** records/results-v0p21b.json has "S3": false (m16 = 2.02e-13 < 2·m4 = 1.63e-12). So "the verdict holds under a variant" has to mean "keeps its RECORDED result", not "still passes". The rule below compares each verdict's result to its own record.
- **Rec 2's candidates can't take the long-double switch.** CUBIT_LD lives in sim/dot5.py. Traced by import and exec chain: v0+12, v0+13 and v0+14 to v0+18 step with their own scipy `expm` loops and never call dot5. So the 32× flags still open (v0+18 E4, v0+13 Q5) need a long-double `expm`. New: `sim/ldx_site/sitecustomize.py` swaps scipy.linalg.expm for a long-double Taylor scaling-and-squaring under CUBIT_LDX=1. It is installed at interpreter start, so no scorer is edited. v0+13 Q5 is a zero check at 8.4e-16 with nothing accumulating, so it is left out on cost grounds.
- **Free data on disk.** v0+32's survey (tests/ld_gap_v0p32.py, /tmp/ldg.json) measured nonzero 32× gaps for v0+3 R2 and R4 and v0+4 F4. These are two scorer families k has not seen. They are added at no run cost.

## Calls
| id | call | confidence |
|---|---|---|
| R1 | the variant-verdict rule (every variant on record keeps the recorded result AND slack ≥ the original) clears v21b S1 and S2 at 1× | high |
| R2 | v21b S3 under V2: it keeps its recorded result (false). Whether its slack grows or shrinks is a coin flip, so whether R1's rule clears it is open; it stays cleared by the 1% rule either way | 50/50 on the slack's sign |
| R3 | KB: a variant that keeps the result but shrinks the slack is NOT cleared; a variant that flips is NOT cleared | high |
| X1 | KB: the long-double `expm` is live: under CUBIT_LDX=1 it returns clongdouble, and v0+18's 1× operands are not bit-identical to double | high |
| X2 | v0+18 E4 at 32×: double vs long double (CUBIT_LDX) changes its operand by less than its slack (3.9e-8), so no flip | high |
| X3 | v0+18 E4's drift/bound ratio at k = 10 is under v0+5 S1's 0.144, so S1 stays the case that pins k | medium |
| K1 | with v0+3 R2, R4, v0+4 F4 and v0+18 E4 added (13 measured drifts), k stays 10 | high |
| K2 | [nobody asked] k = 1 fails on exactly one case (v0+5 S1, ratio 1.44 at k = 1), so k is pinned within a factor of 7 by one measurement | high |
| L131 | Lean: original slack s > 0, variant slack s' ≥ s, a change toward the bar under s keeps the VARIANT on its side | high |
| L132 | Lean: same, for a verdict recorded as under the bar (the zero checks, and S3-type failed calls) | high |
| L133 | KnownBad38: "held under V2, so it holds under every variant" (V2 at 1010, V3 at 990, bar 1000) and "the slack grew, so any change is safe" (slack 20, change 30) | high |

## Scores (appended after the runs; the calls above are unedited)

| call | result | stamp |
|---|---|---|
| R1 | variant-verdict rule: v21b S1 (slack 4.464e-09, kept, grew) and S2 (9.215e-15 → V2 1.068e-14, kept, grew) **cleared** | LIT |
| R2 | S3 keeps its recorded false under V1 and V2, but V2's slack **shrank**: 1.425e-12 → 1.424e-12, a 0.07% change. Under the rule as written (slack ≥ original), S3 is **not cleared**. It goes on the open list by name. The 1% rule no longer governs this class. | LIT (the coin landed on "shrank") |
| R3 | self-test: shrank, flipped, and one bad variant of two are each refused; held-and-grew is cleared | LIT |
| X1 | patch live: returns complex256; v0+18's 1× operands move (E1 7.45e-4, E5 1.75e-3, E4 2.35e-10, E7 1.53e-10) | LIT |
| X2 | v0+18 at 32×: every verdict word identical in double and long double; E4 moves 2.35e-11 vs slack 1.2e-7 | LIT |
| X3 | v0+18 E4's ratio at 32×, 2.35e-11 / B32 8.88e-8 = 2.6e-4, is under S1's 0.144 | LIT |
| K1 | **DEAD.** k = 10 does NOT cover the measured drifts once v0+18 is in. Its E1 and E5 move 2.7e5× and 6.3e5× their k = 10 bounds at 1×. The sweep then found **35** verdicts in the expm family above k's bound. k stays 10 only for the scorers the law fits (12 measured drifts incl. v0+32's three free gaps). See tombstone 052. | DEAD |
| K2 | at k = 1, exactly one measured drift is uncovered: v0+5 S1 (1.44). The next is v0+9 at 1.3e-3. | LIT |
| L131 | `VariantVerdict.carries_above` | LIT* |
| L132 | `VariantVerdict.carries_below`, plus `safe_under_min` (any variant is safe under changes < min(s, s')) | LIT* |
| L133 | KnownBad38: errors=2, by-decide=2 (gate line 2al) | LIT* |

*LIT once the full gate passes.

## What the turn found (not called; observed and done)
1. **The bound law misses the operator norm.** v0+18's long-double move traced to P(f), which uses one expm per point with norm up to 4.7e6. Against 40-digit mpmath, scipy's double expm is off by **3.6e-10** on that matrix; the long-double one by 1.3e-12. Error ≈ ε·‖A‖ = 2.2e-16 × 4.7e6 ≈ 1e-9, which matches the 1.3e-9 gap in P. This error scales with the size of one long evolution, not with step count. k·ε·N (N from run time) cannot see it. E1's long-double gap is *smaller* at 32× (1.3e-4) than at 1× (7.5e-4), as expected for an error that doesn't grow with steps.
2. **The anchor hypothesis is dead** (tombstone 053). Nudging v0+18's vertex by ±1e-14 in double moved E1 by 0 and E5 by ~1e-9, nothing like long double's 7e-4 / 2e-3.
3. **The whole family was swept** (CUBIT_LDX=1, every scorer off dot5, 1×): 120 verdicts in 16 scorers, **0 flipped**. Largest per-operand stake 0.133 (precision_probe Z2, a known-bad built to sit near its line); the largest on a real verdict is 0.012 (v0+18 E1). These now form the screen's **direct class**: cleared by measured stake < 0.1, not by the law. Open: precision_probe Z2. Unscreened at 32×: 105 of 109.
4. v0+10 calls numpy.linalg.det, which has no 80-bit kernel; the patch casts down at that boundary only.
5. My own fault, caught by tracing: a comment added to margins_some.sh line 3 swallowed the folder copy. Fixed by moving the comment to its own line.

GATE v0+37: PASS (233 verdict lines unchanged; 3b: 557 theorems, 0 axioms outside the basics; 2al 2/2; 4aq: variant rule and sweep self-tests PASS, 1x sweep flipped 0). L131–L133 LIT* → LIT.

## v0+37b · after CI 50182977563 (dot-gate PASS, jobs A and B)
Both jobs ran on AMD EPYC 7763 (Zen 3, no AVX-512): V2 identical to V0 there, so this CI run adds no new variant evidence for S1–S3. The recorded sweep (gate line 4aq) printed the same in both jobs: 120 verdicts, 0 flipped. The 1× long-double sweep itself ran only on this machine; CI reprints the record, it does not rerun the sweep.
