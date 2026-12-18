# v0+43 calls — written before any run (2026-12-18)

## Flags first (derived from reading the code, not measured)
- **The simulator's nudge is relative per component; real rounding is absolute.** sim/nudge_site scales each element of dot5's output by
  (1 ± δ). Rounding in V·(e^(−iwΔt)·V†ψ) instead puts an error of about ε·‖ψ‖ into EVERY component, whatever its size. S1 is the slope of
  log(leak), and the leak lives in components R and B with amplitude ≈ √(5e-7) ≈ 7e-4 (design A, t_so 0.003) down to ≈ 4.6e-4 (C).
  On those components the simulator's nudge is about |ψ_RB| ≈ 5e-4 times too small, roughly 2000×. The miss measured over v0+40–41
  was 223–600×. This is a sharper suspect than "accumulation" (the v0+42 lead). It also explains why every SHAPE of the same
  relative nudge (random, fixed, plus, phase) missed by a similar factor: all four scale with the component.
- **Rec 2's floor-only mode already exists.** CUBIT_NUDGE_NORM unset gives δ per call with no ‖H‖Δt term. It is still relative per component,
  so by the flag above it should miss S1 by about as much as the full mode. The new mode this turn is a NORMWISE nudge,
  ψ_k + δ·‖ψ‖·s_k (CUBIT_NUDGE_ABS=1).
- S1's per-step check (Rec 1) runs on design A, t_so 0.003, the smallest leak and so the most sensitive of the eight S1 runs, at 1×.

## Calls
| id | call | confidence |
|---|---|---|
| C1 | along S1's path (A, t_so 0.003, 1×), double's per-step error in the leak components R, B has a median ≥ 100× what the relative nudge would put there (ε·(1+‖H‖Δt)·|ψ_RB|) | medium-high |
| C2 | coherence along the path: \|total error\| ÷ Σ\|per-step error\| < 0.3 (the errors do NOT add up fully coherently) | low |
| N1 | a normwise nudge (fixed signs) brings v5 S1's real ÷ simulated from 223 to ≤ 10 at 32× | medium |
| N2 | the normwise nudge's S1 ratio is at least 20× smaller than the relative nudge's, in both random and fixed modes | medium |
| P1 | S1 drift \|double − long double\| over refines 1–32×: growth exponent p (drift ∝ N^p) is ≥ 0.8 | medium |
| P2 | floor-only relative nudge misses S1 at 32× by ≥ 100× (same blindness as the full relative nudge) | medium-high |
| K1 | leave-one-out on the 6 law cases (fixed mode): the k fitted on the other five covers the held-out case in exactly 5 of 6; S1 is the one it misses | medium |
| L149 | Lean: g·T ≤ η·S and P ≤ g·D ⇒ T·P ≤ η·S·D (tilt × phase split ≤ coupling × step; the gap cancels) | high |
| L150 | Lean: an instance with a tiny gap (g 1) and a big one (g 50) gives the same bound η·S·D | high |
| L151 | KnownBad44: "a small gap makes the propagator's error large" and "the error doesn't grow with the step" | high |

## Appended before the eigenvalue run (after the sweep, before E1/E2 ran)
The sweep showed normwise nudges 70–80× short with p 0.50: a fixed lab-frame pattern random-walks because the state rotates under it.
On the leak components the real errors add 0.114 of fully in line (coin flips: 0.018). An error in the EIGENVALUES, w → w + δ·‖H‖₁·s
(fixed s), is the same every step for the same H and rides along with the rotation.
| id | call | confidence |
|---|---|---|
| E1 | an eigenvalue nudge (CUBIT_NUDGE_EIG=1, fixed signs, δ = ε) brings S1's real ÷ simulated at 32× to ≤ 10 | low-medium |
| E2 | its growth exponent over 1× and 32× is ≥ 0.8 (it adds in line like the real drift) | medium |

## Scores (appended after the runs)
| id | result | measured |
|---|---|---|
| C1 | **held** | median real per-step error on the leak components R, B ÷ what the relative nudge puts there = **663** (300 samples of 27,759 steps). The flag's ~2000 estimate overshot by 3×: the median |ψ_RB| along the path is 2.2e-3, not the end value 7e-4 |
| C2 | **held** | whole vector: \|E\| ÷ (N·mean\|e\|) = 0.011, coin flips 0.006. On the leak components alone: **0.114**, coin flips 0.018. Partly in line where S1 reads, nearly random elsewhere |
| N1 | **dead** | normwise nudge at 32×: real ÷ sim 70 (full) and 80 (floor), not ≤ 10 |
| N2 | **dead** | normwise closes only ~3× (223 → 70), not ≥ 20×. Its growth is p 0.50: a fixed lab-frame pattern random-walks because the state rotates under it (tombstone 066) |
| P1 | **held** | real S1 drift 5.0e-10 (1×) → 1.53e-8 (32×), **p 0.98**: it grows in proportion to the step count |
| P2 | **held** | floor-only relative nudge at 32×: 153× short (≥ 100) |
| K1 | **held** | leave-one-out, both modes: 5/6 covered, the miss is v5 S1. Without S1, fixed signs need only k = 1 |
| E1 | **dead** | eigenvalue nudge at 32×: 1,040× short (tombstone 067) |
| E2 | **dead** | p 0.61 over 1× → 32× |
| L149 | **held** | `Cancel.tilt_times_split`, 0 warnings |
| L150 | **held** | `Cancel.small_and_big_gap` by decide |
| L151 | **held** | KnownBad44: errors 2, by-decide 2 |

## Findings
- **Closure.** The leak-component error measured at 40 digits along one of S1's eight runs, pushed through the slope fit, bounds the
  drift at 9.5e-10. The real 1× drift is 5.0e-10, 0.53 of that bound (AMBER: one run of eight, upper bound). The measured error
  explains the measured drift. None of the five simulator shapes (relative, relative floor, normwise, normwise floor, eigenvalue) does.
- **Why every simulator misses S1: two things, both on the small components.** Real rounding is absolute (~ε per element, so 663×
  the relative nudge on a 2e-3 amplitude), and on those components it adds 11% in line, where any fixed nudge pattern random-walks.
  Each fix this turn addressed only one of the two.
- **S1 alone sets k = 1000.** Leave-one-out: drop S1 and the fixed-sign law class needs k = 1. The other five law cases are honest
  evidence for the simulator; S1 is outside its model and needs its own bound, which the 40-digit check now supplies.

## Gate
GATE v0+43: PASS · Dot.lean 0 errors 0 warnings · 2ar KB44 2/2 · 4aw self-test PASS, leave-one-out 5/6 (S1) · 233 verdicts identical · no number moved · 71 labelled · L149 L150 L151 LIT* → LIT
