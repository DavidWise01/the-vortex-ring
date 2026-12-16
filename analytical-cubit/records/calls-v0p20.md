# Calls · analytical cubit · v0+20 · 2026-12-16 (appended; v0 to v0+19b untouched)

## Rec 1 · the line heights, predicted before they're measured
**Rethink of the gradient story first.** With g = (ΔB/2)·(S(1,1) content of the far singlet) ≈ (ΔB/2)(√2 t/Δ), the leak per turn is
(g/Δ)² ∝ ΔB² t² / Δ⁴ ≈ 1e-17 at ε_off −16000. That is twelve orders below the measured line (6.5e-6), and it falls with |ε_off| while
the line rises. **The gradient turn can't be the source.** It sets *when* (the phase Δ·τ is accumulated while parked), not *how much*.

**The derivation used instead:** the singlet pair is excited by the RAMP, not the gradient. Going from ε = 0 to ε_off (and back) the
mixing angle turns at θ̇ = u̇/2 (u = arctan(ε/√8), v0+17), and first-order adiabatic perturbation theory gives the amplitude left in the
upper singlet: a = ∫ θ̇ · exp(i ∫ Δ dt′) dt, with Δ = √8 sec u. The ramp out leaves a, the ramp back leaves a, and the turn in between
adds phase Δ(ε_off)·τ. Their interference is the 2π/Δ line, with height **H ≈ 2|a|²** (two paths, equal size). No free constant.
The integral is evaluated by quadrature on the p 3 ramp shape at T_R 9 (2·10⁶ points); it never calls the simulator.

| id | call | scored by |
|----|------|-----------|
| H1 | Shape across biases: H_pred/H_meas is the same, within ×2, at the three measured biases (−8000, −16000, −32000) | quadrature vs v0+19 |
| H2 | Absolute: H_pred = 2|a|² matches the measured line within ×3 at −16000, with no constant fitted | quadrature vs v0+19 |
| H3 | HELD OUT: at ε_off −4000 and −64000 (never simulated before this call), the measured line is within ×3 of 2|a|² | simulator, after |
| H4 | Mechanism: the integrand's weight sits mid-ramp, not at the ε_off end (the half of |a| comes from x > 0.1) | quadrature |
| H5 | KNOWN-BAD: the gradient-leak formula (g/Δ)² misses the measured line by > 10⁶ at every bias | must make noise |

## Rec 2 · single-threaded maths, everywhere
`OPENBLAS_NUM_THREADS=1` and `OMP_NUM_THREADS=1`, exported at the top of check.sh and set in the CI job env; records rebuilt locally
under them. Caution written first: the matrices here are 3×3 to 5×5, and OpenBLAS doesn't normally thread matrices that small, so
this may not be the cause.
| id | call | scored by |
|----|------|-----------|
| T1 | Locally, the scorers re-run with 2 threads move some result (any leaf ≠ 0) compared to the 1-thread records | report |
| T2 | CI with 1 thread: the exact class's largest move falls below 0.1× its tolerance (it was 0.93×) | CI report |
| T3 | CI with 1 thread: the residual class's largest move falls below 1e-12 | CI report |
If T1 is DEAD (threads change nothing here), T2 and T3 are expected DEAD too, and the cause is still unknown.

## Rec 3 · Lean: grouping changes a rounded sum, never an exact one
Rounded addition at one significant digit: rnd n keeps n's leading digit (floor), a ⊕ b = rnd (a + b).
| id | call | scored by |
|----|------|-----------|
| L75 | Exact: a list summed in any split point gives the same total: sum l = sum (take k l) + sum (drop k l) | induction |
| L76 | Exact: (a + b) + c = a + (b + c) for all a b c, so any grouping of three agrees | omega |
| L77 | Rounded: (5 ⊕ 6) ⊕ 90 = 100 but 5 ⊕ (6 ⊕ 90) = 90, so the grouping changes the total | decide |
| L78 | KNOWN-BAD (KnownBad21): "rounded addition is associative" on that triple, and "rounded addition loses nothing": 5 ⊕ 96 = 101. Both FALSE | exactly 2 errors |

## Competing hypothesis (written before ANY v0+20 run, after reading the simulator's ramp)
`make()` steps the ramp piecewise-constant at **nper = 1000 steps per unit time** (dt = 1e-3). At ε_off −16000, **Δ·dt ≈ 16 rad per
step**; at −32000, 32 rad. A continuous ramp is adiabatically suppressed there, but a stepped one isn't: each step jumps the mixing angle
by Δθ_k and the jumps add with phases Δ·dt·k, a series of small sudden kicks. So the ripple's height may be partly or wholly a
**time-step artifact**, and that would also explain why it GROWS with |ε_off| (coarser relative to Δ).
| id | call | scored by |
|----|------|-----------|
| H6 | At ε_off −16000 (p 3, T_R 9), refining the ramp step (nper 1000 → 4000 → 16000) changes the 2π/Δ line by more than ×2. If so, the recorded ripple is numerical, not physical | simulator, step refinement |
| H7 | The refined (converged) line agrees with the continuous-ramp quadrature 2|a|² within ×3, better than nper 1000 does | both |
| H8 | KNOWN-BAD (instrument): a deliberately coarse ramp (nper 250) gives a LARGER line than nper 1000 | must make noise |
If H6 is LIT, H1–H3 are scored against the converged simulator, and every ripple, envelope and tie-rule margin since v0+14 carries a
step-size caveat until rebuilt.

## First-run scores (appended; calls above untouched)
**H6 DEAD by its threshold:** the line went 6.46e-6 → 3.32e-6 → 3.31e-6 for nper 1000 → 4000 → 16000, ×1.95, under the ×2 called.
The step matters (nper 1000 nearly doubles the line) and is converged by nper 4000 (0.3% to 16000).
**H8 FAIL, my known-bad was silent:** nper 250 gave 6.03e-6, LESS than nper 1000's 6.46e-6. Under-resolution isn't monotone (the kicks
add with phases Δ·dt·k, so coarser can land on a smaller sum). A known-bad that doesn't make noise can't stay a known-bad: it is
**reclassified as a scored call (H8 DEAD)**, and the reclassification is recorded here.
**H7, scored from the data:** the run's code skipped it because H6 missed its threshold, which was an instrument bug, not the call.
The data answer it: converged line / 2|a|² = **0.99** (3.31e-6 vs 3.33e-6), against 1.94 at nper 1000. **H7 LIT.**
**H1 DEAD** (ratios 0.96 · 1.94 · 2.24 at nper 1000: the shape differs by ×2.3). **H2 LIT** (1.94 within ×3). **H3 LIT** at nper 1000
(0.84 · 1.68), but measured with the under-resolved step. **H4 LIT by its threshold, but uninformative:** the x > 0.1 part alone is ~50×
|a|, so the amplitude is a small remainder of large cancelling pieces, not something localized. **H5 PASS** (gradient leak ≥ 1.6e13× off).

## Second round (written before the converged re-run)
Every bias re-measured with the ramp step scaled to the gap: nper = max(4000, 4000·|ε_off|/16000), so Δ·dt ≤ 4 rad everywhere.
| id | call | scored by |
|----|------|-----------|
| H9 | Converged: measured / 2|a|² lies in [0.67, 1.5] at all five biases (−4000 … −64000) | simulator + quadrature |
| H10 | Converged: the 2π/Δ line no longer grows with |ε_off|: the −64000 line is within ×1.5 of the −8000 line (2|a|² is flat: 3.4e-6 to 3.7e-6) | simulator |

## Second-round and remaining scores (appended)
**H9 LIT:** with the step scaled to the gap, measured / 2|a|² = 1.18 · 0.95 · 0.99 · 1.00 · 0.93 at −4000 … −64000. The line height is
the ramp's first-order adiabatic leak, two paths interfering: **H ≈ 2|a|², no constant fitted.** **H10 LIT:** converged, the −64000 line is
0.96× the −8000 line. **The growth with |ε_off| seen in v0+19 was the time step** (tombstone 031). **H7 LIT** (0.99 vs 1.94 at nper 1000).
What the derivation also showed nobody asked for: the default step biases the operating point too. At −16000 the fold is 10.344 at
nper 1000 and **10.419 converged** (P 0.999854 → 0.999860). That's 75× the fold's declared ±1e-3 class, because the class covers
repeatability across machines, not discretization error. **Every number since v0+8 was computed at nper 1000.**
**Rec 2. T1 DEAD:** records rebuilt single-threaded are **bit-identical** to the two-threaded ones (report: no number moved). Thread
order isn't the cause here, as the caution said. T2 and T3: scored by CI, expected DEAD.
**Rec 3.** L75 · L76 · L77 **LIT** · L78 **PASS** (KnownBad21 2/2 by decide). Axioms: propext, Quot.sound (428 theorems).
**T2 DEAD, T3 DEAD** (CI run 49868168149, an Intel Xeon 6975P-C, single-threaded). Exact class still 9.2e-10 = **0.93×**, at the same leaf
(results-v0p13 fine16[111][1]); residual class still 4.3e-10. The numbers are identical to the 4-thread run, so thread count isn't the cause on
CI either. What's left between CI and here: the CPU model itself (6975P-C / 8573C / EPYC there, this Xeon here). The second residual line
(1.74×) is the P4 self-test's planted fault, as designed.
