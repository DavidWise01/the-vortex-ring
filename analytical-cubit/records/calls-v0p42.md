# v0+42 calls — written before any run (2026-12-18)

## Flags first (derived, not measured)
- **The gap hypothesis predicts its own failure for the propagator.** dot5.step applies V·exp(−iwΔt)·V†. Near an avoided crossing, V's error is ≈ ε‖H‖/gap, but it is a rotation inside the near-degenerate pair, where the propagator is ≈ exp(−iλΔt)·I. A rotation there changes the result by about (ε‖H‖/gap)·|e^(−iw₁Δt) − e^(−iw₂Δt)| ≤ (ε‖H‖/gap)·min(gap·Δt, 2) ≤ ε‖H‖Δt. The 1/gap cancels, leaving the same size the simulator already uses. Prediction: the gap ratio will NOT come out 200–600 in the direction needed, or if it does, it won't explain S1. Rec 1's recalibration is conditional on the ratio holding, so it runs only if G2 holds.
- **Which side is wrong has never been checked for v0+5 S1.** Its "measured drift" is |long double − double|. v0+5 takes single steps with ‖H‖·Δt up to 6.3e5, where the long-double Taylor propagator scales and squares about 22 times. If the long-double side is the inaccurate one there, the simulator was chasing an error double doesn't have. A 40-digit mpmath referee on captured v0+5 steps decides it (v0+37 did the same for v0+18).

## Calls
| id | call | confidence |
|---|---|---|
| G1 | the gap log records, for v0+5 and v0+7, the smallest eigenvalue gap relative to ‖H‖ over all dot5 steps, and the smallest gap·Δt | high |
| G2 | v0+7's smallest relative gap is NOT 200–600× larger than v0+5's (the ratio lands outside [200, 600]) | medium |
| G3 | the amplification the propagator actually feels, (‖H‖/gap)·min(gap·Δt, 2) ÷ ‖H‖Δt, stays ≤ 1 at every logged step in both scorers | high |
| R1 | referee: on the v0+5 steps with the largest ‖H‖·Δt, double's error against 40-digit mpmath is ≤ 10·ε·(1 + ‖H‖·Δt) | medium |
| R2 | referee: the long-double propagator's error on those same steps is smaller than double's | medium |
| M1 | the screen names a simulator mode for every directly measured verdict: random for the direct (expm) class, fixed for the law class; the policy covers every measured case at k ≤ 1000 except v0+5 S1 | medium |
| M2 | KB: a planted verdict whose drift exceeds k·D_sim under its named mode is reported uncovered, not silently cleared | high |
| L146 | Lean: for the 2×2 matrix [[λ₁, η], [η, λ₂]] with gap g = λ₁ − λ₂, an eigenvector (1, t) with t = T/S ≥ 0 satisfies η·T² + g·T·S = η·S², and then g·T ≤ η·S: the tilt is at most η/g | high |
| L147 | Lean: a worked instance (η 4, g 6, tilt 1/2 ≤ 2/3) checks | high |
| L148 | KnownBad43: "an eigenvector's error is at most the matrix's error" (zero gap: η 0, g 0, tilt 1) and "the tilt is bounded by η over the matrix's size, not its gap" (size 12 > gap 6) | high |

## Scores (appended after the runs)
| id | result | measured |
|---|---|---|
| G1 | **held** | logged on all 356,040 (v0+5) and 408,102 (v0+7) dot5 steps. First cut was useless: the raw minimum gap is exactly 0 in both, because exact degeneracies sit in every v0+7 step and in 141,468 v0+5 steps. Fixed to the smallest gap above 1e-12·‖H‖ (tombstone 064) |
| G2 | **held** | smallest nonzero gap/‖H‖: v0+5 1.12e-12, v0+7 3.02e-12, a ratio of **2.68**. The hypothesis needed 200–600. **The gap hypothesis is dead** (tombstone 062) |
| G3 | **hollow** | (‖H‖/g)·min(gΔt, 2)/(‖H‖Δt) = min(gΔt, 2)/(gΔt), which is ≤ 1 for every g > 0. It's algebra, not a measurement, and could not fail (tombstone 063). The flag's derivation stands; the call adds nothing to it |
| R1 | **held** | biggest v0+5 leap (‖H‖Δt 6.29e5): double's error vs 40 digits = **0.30** units of ε·(1+‖H‖Δt) (≤ 10). Self-test: a planted 1e-8 reads 71.7 units → caught. The first plant (1e-9 = 7.3 units) was below the bar and was raised |
| R2 | **held** | on the same step, long double's error is 0.0017 units, 180× closer than double. So on the v0+5 leap the "measured drift" is double's error, as assumed. (On v0+7's leap, long double is the WORSE one, 1.4e-3 vs 3.2e-6 units; not called, recorded) |
| M1 | **broke on its exception** | the policy clears 33/33 direct (random), 6/6 law (fixed), 6/6 exact/variant (no simulator), and 19/19 jumpers (random ladder). The exception I called, v0+5 S1, is cleared too. That's because k = 1000 was calibrated ON S1 (need 585 random, 223 fixed): **law-class clearance is calibration, not independent evidence** |
| M2 | **held** | planted law and direct verdicts 10× past k·D_sim are NOT cleared, and the other mode's clearance is reported separately |
| L146 | **held** | `Tilt.tilt_le` compiles: 0 errors, 0 warnings |
| L147 | **held** | `Tilt.instance_4_6` by decide |
| L148 | **held** | KnownBad43: errors 2, by-decide 2 |

## Findings
- **Each step's error is the right size; what's off is how the errors accumulate.** The referee puts double's error on the biggest v0+5 leap at 0.30·ε·(1+‖H‖Δt), the size the simulator already uses. The missing 200–600× therefore lives in accumulation. v0+31 recorded S1's drift moving in ONE direction and growing ×2.25–3.07 per halving of Δt. Halving doubles N, so that is faster than even same-sign addition (×2) and far faster than random (×1.41). The error doesn't shrink as steps get smaller: its floor is ε per step, not ε·‖H‖Δt (AMBER lead, next turn).
- **Fixed is NOT a conservative bound per verdict.** On the direct class, fixed clears only 23/33 where random clears 33/33: a mixed-sign pattern can cancel on small states. "Fixed bounds the smooth cases" holds on the 6 law cases (all 6 clear both ways), not as a general rule.
- **Rec 1's recalibration was not run.** It was conditional on the ratio landing in 200–600; it landed at 2.68. A gap-scaled nudge would move S1's simulated drift by about 3×, not 300×. Not worth a 32× sweep.

## Gate
GATE v0+42: PASS · Dot.lean 0 errors 0 warnings · 2aq KB43 2/2 · 4av self-test PASS, not cleared: none · 233 verdicts identical · no number moved · 70 labelled · L146 L147 L148 LIT* → LIT

## v0+42b · CI
CI 50327794630 (b9f6f12): gate (A) success · gate (B) success · both on AMD EPYC 9V45 96-Core · machines: 7 CPU models, 0 disagreements · ci_watch PASS. Run 50327748393 (860f213: the same content plus four stray __pycache__ files, untracked in b9f6f12) was still pending when this was recorded, and ci_watch will check it next time.
