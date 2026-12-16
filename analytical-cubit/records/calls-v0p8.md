# Calls · analytical cubit · v0+8 · 2026-12-15 (appended; v0 to v0+7 untouched)

## Rec 1 · BB1 in the five-level model, with real exchange pulses
Sequence in time order: Rx(π) · Rz(−φ) · Rx(π) · Rz(−2φ) · Rx(2π) · Rz(2φ) · Rx(π) (the final Rz(φ) changes no
population and is dropped). φ = arccos(−1/4).
- x-turns: the gradient at ε_off. Rx(π) takes π/ΔB, Rx(2π) takes 2π/ΔB; the hum J_off stays on.
- z-turns: soft-landing exchange pulses (T = 6). Exchange phase Φ gives Rz(−Φ), so a target Rz(θ) needs
  Φ ≡ −θ (mod 2π); the hold is solved from Φ = ramp area + J_on·hold. The gradient STAYS ON during these pulses.
"Naive" uses the solved holds. "Calibrated" tunes the three holds at δ = 0 (a closed-loop calibration, as on a
device), then freezes them.
Nuclear wobble: δ = ΔB_z difference ~ N(0, 2σ_hf²), σ_hf = 0.1·ΔB; 20-node Gauss–Hermite average.

| id | call | scored by |
|----|------|-----------|
| B1 | Plain swap (the v0+7 scanned pulse), five-level: nuclear loss 0.047 ± 0.005 | five-level |
| B2 | BB1 naive, δ = 0: P(swap) ≥ 0.99 | five-level |
| B3 | BB1 naive recovers ≥ 80% of the plain loss | five-level |
| B4 | BB1 calibrated: P(swap) at δ = 0 ≥ 0.999, and it recovers ≥ 90% | five-level |
| B5 | Leak into (0,2) after the full BB1 sequence ≤ 1e-3 | five-level |
| B6 | Tilt noise σ_ε 0.1 (quasi-static, shared by all exchange pulses), no nuclear field: BB1-calibrated loss ≥ 1.5 × plain's (three exchange pulses where plain has one) | five-level, 12-node |
| B7 | KNOWN-BAD: BB1 with φ = 0 (all turns along x: Rx(5π)) loses MORE than plain | must make noise |

## Rec 2 · split the gate
| id | call | scored by |
|----|------|-----------|
| G1 | scripts/check_fast.sh runs all Lean checks and every scorer that takes < 15 s, in < 60 s total | timed |
| G2 | scripts/check.sh stays the full gate (everything); CI keeps running the full gate | file |
| G3 | KNOWN-BAD for the split: drop one KnownBad*.lean from the fast gate's list and the fast gate's own coverage check fails | must make noise |

## Rec 3 · Lean: BB1 first-order cancellation, exact
Rationals alone are NOT enough as I worded it: sin φ = √15/4. Arithmetic is exact in ℚ(√15), with numbers as integer
pairs (a, b) = (a + b√15)/16. In the toggling frame the correction block's first-order error is
π·n_φ + 2π·(n_3φ reflected across n_φ) + π·n_φ, and the target adds π·x̂.

| id | call | scored by |
|----|------|-----------|
| L24 | n_φ and n_3φ (built by double- and triple-angle steps) are unit vectors | decide |
| L25 | The reflection of n_3φ across n_φ is n_−φ = (cos φ, −sin φ) | decide |
| L26 | The total first-order error vector is exactly 0 | decide |
| L27 | Known-bad: φ = 90° and φ = 120° also cancel (both FALSE) | exactly 2 errors |

## Second round (written before ITS run)
B4 calibrated at δ = 0 only, unbounded. It moved the three exchange phases by −1.13, +0.52 and −2.21 rad: a different
sequence that swaps perfectly at δ = 0 (0.99996) but is no longer BB1, and loses 0.134 under nuclear wobble.
B6's premise was wrong: in BB1 the swap is the gradient's Rx(π), and exchange only steers the correction turns.
My "plain" pulse puts an exchange pulse inside the swap; a direct Rx(π) needs none.

| id | call | scored by |
|----|------|-----------|
| B4b | Calibration BOUNDED to ±0.15 rad of each BB1 phase (Powell, δ = 0 objective): P(δ=0) ≥ 0.998 and recovery ≥ 94% | five-level |
| B6b | The direct swap Rx(π) (no exchange pulse) loses < 1e-3 under tilt noise σ_ε 0.1, so BB1's 0.0026 is the honest tilt cost of the correction | five-level |

## Scores (appended after the runs)
| id | score | measured |
|----|-------|----------|
| B1 | LIT | plain swap P 0.9997, nuclear loss 0.0479 |
| B2 | LIT | BB1 naive at δ = 0: P 0.9944 |
| B3 | LIT | BB1 naive nuclear loss 0.0017 vs 0.0479: **96.4% recovered**, with real exchange pulses and the gradient on throughout |
| B4 | DEAD | unbounded δ = 0 calibration: P 0.99996 but nuclear loss 0.134 (WORSE than plain by 2.8×). It moved the phases by −1.13, +0.52, −2.21 rad: no longer BB1 |
| B4b | DEAD | bounded ±0.15 rad: all three shifts hit the bounds; P 0.99657, recovery 86.8%. A δ = 0 objective buys fidelity at δ = 0 by spending robustness |
| B5 | LIT | leak 2.2e-4 (bounded-calibration holds; 3.8e-5 with the unbounded holds) |
| B6 | DEAD | predicted BB1 tilt loss ≥ 1.5 × plain; measured 0.0026 vs 0.0400 (0.07×). Wrong premise: plain hides an exchange pulse inside its swap |
| B6b | LIT | direct Rx(π) tilt loss 4.7e-12; BB1 tilt loss 0.0030. BB1 costs ~0.003 of tilt fragility to buy 0.046 of nuclear robustness |
| B7 | PASS | known-bad φ = 0: loss 0.453, it made noise |
| G1 | LIT | fast gate 36 s, 244 theorems, 9 known-bads, 3 scorers |
| G2 | LIT | check.sh keeps everything and adds 2i, 4l, 4m; CI unchanged |
| G3 | PASS | KnownBad9 dropped from the list → "F0 MISSING", FAST COVERAGE: FAIL, rc 1 |
| L24 | LIT | unit_phi, n3 (44, −12)/64, unit_3phi (4096) by decide |
| L25 | LIT | reflect_is_minus_phi |
| L26 | LIT | first_order_zero |
| L27 | PASS | 90° and 120° rejected, both by decide (x errors +1024 and −1024) |
Lesson kept: **the naive holds are the result.** The 0.0056 shortfall at δ = 0 comes from the gradient turning during the
exchange pulses. No phase tweak removes it without unbuilding BB1. The fix is a calibration whose objective is the
average over δ, not δ = 0.
