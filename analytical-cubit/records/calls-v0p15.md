# Calls · analytical cubit · v0+15 · 2026-12-16 (appended; v0 to v0+14 untouched)
Default: ε_off −16000, T_R 9, soft landing. Exact 3-level model; holds re-solved for every shape.

## Rec 1 · a fast-gate budget that is real, but fair
Before it runs, the fast gate checks that the machine is idle: 1-minute load average < 0.5 AND no other `run_calls` or `lean` process
running. Idle: the run FAILS if it takes over 60 s (FAST_BUDGET overrides 60, for the known-bad). Not idle: it reports
"BUDGET: not measured" and the budget can neither pass nor fail (the checks themselves still gate).

| id | call | scored by |
|----|------|-----------|
| B1 | Idle, default budget: the fast gate passes and prints "BUDGET: PASS" with its time | run |
| B2 | KNOWN-BAD: idle, FAST_BUDGET=1: the gate must FAIL on the budget alone | must make noise |
| B3 | KNOWN-BAD: with a CPU burner running alongside: "BUDGET: not measured", and the gate's verdict is decided by the checks only | must make noise |

## Rec 2 · shape the ramp's far end
Shapes, in u(x) = U0·g(x), x = s/T_R, ε = √8·tan u:
- soft landing (now): g = 1 − sin(πx/2) (zero slope at the landing, a kink where it leaves ε_off);
- **cosine**: g = (1 + cos πx)/2 (zero slope at BOTH ends);
- linear (known-bad): g = 1 − x (kinks at both ends).
Reasoning before the run: the soft landing's kink sits at ε_off, where the gap Δ ≈ 16000 suppresses excitation. So the far end may matter
little, and the cosine's different speed near the landing may matter more. I can't tell which way. Called anyway:

| id | call | scored by |
|----|------|-----------|
| S1 | At T_R 9 the cosine's ripple is < half the soft landing's (2.3e-6) | 3-level |
| S2 | The cosine's P at the vertex is no worse than the soft landing's 0.999728, by the tie rule | 3-level + floor rule |
| S3 | The cosine's fold is within ±2 of 13.09 | 3-level |
| S4 | KNOWN-BAD: the linear ramp (kinks at both ends) at T_R 9 has a ripple > 2× the soft landing's | must make noise |
If S1 and S2 are LIT, a five-level check comes before any change of default (a second round, written first).

## Rec 3 · Lean: the tie rule is symmetric and monotone
tie(d, a, b) := d ≤ a + b ∧ −d ≤ a + b (|d| ≤ a + b, without abs).

| id | call | scored by |
|----|------|-----------|
| L53 | Symmetric: tie(d, a, b) ↔ tie(−d, b, a): swapping the two results keeps a TIE a TIE, and a non-tie a non-tie | omega |
| L54 | Monotone: a ≤ a′ and tie(d, a, b) → tie(d, a′, b) (widening a ripple can only make a TIE, never undo one) | omega |
| L55 | Contrapositive: not tie at a′ and a ≤ a′ → not tie at a (a LIT under a wider ripple was a LIT under the narrower one) | omega |
| L56 | The verdict on the two recorded cases: D3 (3.7 vs 2.4 + 2.2) is TIE; H2 (29 vs 4.0 + 3.1) is LIT, in units of 1e-5 | decide |
| L57 | KNOWN-BAD: widening a ripple turns a TIE into a LIT; and a swap changes a TIE into a non-tie. Both FALSE | exactly 2 errors |

## Second round (written after S1–S4, before these ran)
The cosine lost on every count (ripple 8× larger). Re-examined: near the landing both shapes go as g ≈ c·(1 − x)², with c = π²/8 for the
soft landing and π²/4 for the cosine: twice as steep. So the cosine crosses the small-gap region in 1/√2 of the time. The far end barely
matters (Δ ≈ 16000 there). **What sets the ripple is the time spent near the landing.**
| id | call | scored by |
|----|------|-----------|
| S5 | Landing-speed test: a soft landing at T_R = 9/√2 = 6.36 has a ripple within ×2 of the cosine's at T_R 9 (1.86e-5) | 3-level |
| S6 | A gentler landing, g = (1 − sin(πx/2))^1.5 (approach ∝ (1 − x)³), at T_R 9: ripple below the soft landing's 2.26e-6 | 3-level |
| S7 | Its P is no worse than the soft landing's, by the tie rule | 3-level + floor rule |

## Third round (written after S5–S7, before this ran)
The gentle landing won in the 3-level model (ripple 1.2e-7, P 0.999806). Before it becomes the default, a five-level check at ε_off −16000,
T_R 9, gentle landing (2-unit grid, robust vertex):
| id | call | scored by |
|----|------|-----------|
| G1 | Five-level fold within 0.3 of the 3-level 11.98 | five-level |
| G2 | Five-level P at the vertex beats the soft landing's 0.999728, by the tie rule | five-level + rule |
| G3 | Leak after BB1 at the vertex ≤ 2e-4 | five-level |
All three LIT → default becomes (ε_off −16000, T_R 9, gentle landing).

## Scores (appended after the runs)
| id | score | measured |
|----|-------|----------|
| B1 | LIT | idle (load 0.29): "BUDGET: PASS (44 s ≤ 60 s)" |
| B2 | PASS (2nd try) | 1st try: B1's own run left load 0.68, so "not measured" (silent). After waiting 85 s for load < 0.4: "BUDGET: FAIL (39 s > 1 s)", gate rc 1. Made noise |
| B3 | PASS | burner running: "BUDGET: not measured (load 0.96, other processes 1)"; the checks still decided the verdict |
| S0 | PASS | the soft landing reproduces v0+14 |
| S1 | DEAD | cosine ripple 1.86e-5, 8.25× LARGER than the soft landing's |
| S2 | DEAD | cosine P 0.999546, worse by the rule |
| S3 | DEAD | cosine fold 15.68 |
| S4 | PASS | linear ramp ripple 2.07e-4, made noise |
| S5 | LIT | landing-speed test: soft landing at T_R 6.36, ripple 2.49e-5 vs cosine at 9, 1.86e-5 (ratio 1.34) |
| S6 | LIT | gentle landing ripple **1.22e-7** (18× below the soft landing) |
| S7 | LIT | gentle P 0.999806 vs 0.999728: +7.8e-5 ≫ floor 2.4e-6 |
| G1 | LIT | five-level gentle fold 11.977 |
| G2 | LIT | five-level gentle P 0.999806 |
| G3 | LIT | leak 7.7e-7 (soft landing 4.8e-5) |
| L53–L56 | LIT | tie_swap, tie_widen, not_tie_narrow, recorded; propext / Quot.sound only |
| L57 | PASS | KnownBad16: widening unties ✗, swap unties ✗ |
**Finding:** what sets the ripple is the time spent near the landing, not the far end. Both ramps approach as c·(1 − x)² and the cosine's
c is twice the soft landing's; the gentle landing approaches as (1 − x)³. **New default: ε_off −16000, T_R 9, gentle landing
g = (1 − sin(πx/2))^1.5**: ripple 1.2e-7, P 0.999806, leak 7.7e-7, fold 11.98.
**Gate note:** after a fast-gate run the 1-minute load needs ≈ 85 s to fall below 0.4, so back-to-back runs read "not measured".
