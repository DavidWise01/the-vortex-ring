# Calls · analytical cubit · v0+21 · 2026-12-16 (appended; v0 to v0+20b untouched)

## Rec 1 · the operating point, rebuilt at a converged step
Every schedule recomputed with the ramp step scaled to the gap (nper = 4000·|ε_off|/16000, min 4000; Δ·dt ≤ 4): p 1.5, p 2, p 3, p 4, Hann,
at ε_off −16000, T_R 9, exact 3-level. Fold, P at the vertex, envelope over the fold's ±1e-3 class. Tie rule: margin = envelope (v0+19).
**Expected to survive, written now:** v0+18 E8 on the envelope floor gave p 3 > p 1.5 LIT, p 3 > p 2 LIT, p 3 > Hann LIT, p 3 vs p 4 TIE.
Converged envelopes should be about half the nper-1000 ones (v0+20), so margins shrink and verdicts can only firm up or stay.
| id | call | scored by |
|----|------|-----------|
| C1 | p 3 still beats p 1.5, p 2 and Hann by the tie rule (3 LIT), so the default stays p 3 | v21 scorer |
| C2 | p 3 vs p 4 stays a TIE (the margin from p 4's envelope still exceeds ΔP) | v21 scorer |
| C3 | The envelope ordering p 2 < p 1.5 < Hann < p 3 < p 4 holds converged | v21 scorer |
| C4 | Every fold moves by more than 0.01 from its nper-1000 value (the step bias isn't special to p 3) | v21 scorer vs records |
| C5 | Converged envelopes are 0.3× to 0.8× their nper-1000 values, for every schedule | v21 scorer vs v0+18 |
| C6 | ACCURACY CHECK (new, in the gate): halving the step (nper 4000 → 8000) moves the p 3 fold by ≤ 1e-3 | must pass |
| C7 | KNOWN-BAD: the same check at the old step (nper 1000 → 2000) moves the fold by > 1e-3 | must make noise |

## Rec 2 · the 0.93× leaf
The leaf is `fine16[111]` = P at f = 25.75 on the v0+13 grid at ε_off −16000. Nothing is special at f = 25.75 (the fold is near 12).
**Derivation, written before any probe:** each parked gradient turn runs for th/ΔB ≈ 314 to 628 time units under a Hamiltonian with
entries up to |ε_off| = 16000, so the evolution carries ~10⁷ radians of phase. A double-precision phase of size Φ is only known to
ε_mach·Φ ≈ 2.2e-16 × 1.6e4 × 1.26e3 ≈ **4.5e-9** (total hold 4π/ΔB). That bound is global: it says nothing special about f = 25.75. It
is the floor for EVERY P computed through the parked holds, and it scales linearly with |ε_off|. The exact class (1e-9 relative)
asks for more than the arithmetic has.
| id | call | scored by |
|----|------|-----------|
| S1 | Across forced CPU kernels (SkylakeX, Haswell, Sandybridge, Prescott), P at f = 25.75 spreads by ≤ 4.5e-9 (the derived bound) | kernel probe |
| S2 | It's not a spot: P at f = 12, 20 and 26 spreads by the same order (each within ×10 of the f = 25.75 spread) | kernel probe |
| S3 | The spread scales with |ε_off|: at −4000 it is ≥ 2× smaller than at −16000 (median over the four f) | kernel probe |
| S4 | KNOWN-BAD: a single kernel run twice gives a spread of exactly 0 (the probe can see 0 when there is nothing) | must make noise |
If S1–S3 hold, the exact class gets an absolute floor set by the derivation (ε_mach · max|ε_off| · total hold), with the reason recorded.

## Rec 3 · Lean: a stepped evolution's error
Scaled ℕ model: a step with phase x = Δ·dt and angle jump j has error e ≤ x²·j / 2.
| id | call | scored by |
|----|------|-----------|
| L79 | The errors of a list of steps add up to at most the sum of their bounds (induction) | Lean |
| L80 | Halving the phase per step (x = 2y → y) divides the per-step bound by 4: (2y)²·j/2 = 4·(y²·j/2) when y²·j is even | omega/ring-free |
| L81 | Concrete: x 4, j 6 → bound 48; x 2, j 6 → 12 | decide |
| L82 | KNOWN-BAD (KnownBad22): "a finer step never changes the answer": a left-endpoint sum of n² over 0..4 is the same with 2 steps and 4 steps (8 vs 14); and "a nonzero step has zero bound": 3²·2/2 = 0. Both FALSE | exactly 2 errors |

## First-run scores (appended; calls above untouched)
**C1 LIT** (p 3 over p 1.5 / p 2 / Hann: ΔP 5.3e-5 / 2.4e-5 / 1.2e-4 against margins 4.7e-6 / 4.4e-6 / 9.4e-6). **C2 LIT** (p 3 vs p 4 TIE).
Default stays p 3. **C3 DEAD:** Hann (5.1e-6) and p 3 (4.3e-6) swap; the rest of the order holds. **C4 DEAD:** only p 3 (+0.071) and p 4
(−2.135, a jump to another maximum of a flat P curve) moved more than 0.01; p 1.5, p 2 and Hann moved ≤ 0.002. The step bias is
shape-specific. **C5 DEAD:** converged / nper 1000 = 0.95 · 0.31 · 0.54 · 1.05 · 1.08, not all in 0.3–0.8.
**C6 FAIL: the accuracy check failed at nper 4000.** Halving the step moved the p 3 fold by 2.6e-3. v0+20 said "converged by nper 4000"
from the LINE height (0.3%), while its own table showed the fold at 10.416 (4000) vs 10.419 (16000). The fold converges more slowly
than the line, and I read the wrong column. **C7 PASS** (nper 1000 → 2000: 6.1e-2).

## Second round (written before it ran)
| id | call | scored by |
|----|------|-----------|
| C8 | Halving from nper 8000 → 16000 moves the p 3 fold by ≤ 1e-3. If not, 16000 → 32000 does | step ladder |
| C9 | At the first step that passes C8, the four tie-rule verdicts are unchanged (3 LIT, p 4 TIE) | v21 scorer |
| C10 | At that step, the p 4 fold lands within 0.1 of its nper-4000 value (8.81), so the jump is a real change of maximum, not noise | v21 scorer |
Instrument note (before the kernel probe is scored): SkylakeX is dropped from the probe's kernel list, because it needs AVX-512, which the
AMD runner of v0+18 lacked and a forced kernel would crash. The probe uses Haswell, Sandybridge and Prescott.

## Rec 2 scores, both runs (appended)
**Four kernels (with SkylakeX):** S1 LIT (9.2e-10 ≤ 4.5e-9) · S2 LIT · S3 LIT (×8.6) · S4 PASS. The probe reproduced CI's exact move, 9.2e-10.
**Three kernels (without SkylakeX), the run the gate keeps:** spreads collapse to **1e-13 to 1e-12**. S1 LIT and S2 LIT only trivially, and
**S3 DEAD** (×0.2). **My conditioning derivation was the wrong cause.** ε_mach·|ε|·T is an upper bound nobody reaches. The 9.2e-10 is the
gap between this machine's **AVX-512 (SkylakeX) BLAS kernel and every other kernel**, which agree with each other to ~1e-13. The records
were built here, on the one kernel that disagrees with every other machine.
## Rec 2 · second round (written before it runs)
Fix instead of widening: `OPENBLAS_CORETYPE=Haswell` exported in check.sh and in CI, and records rebuilt under it.
| id | call | scored by |
|----|------|-----------|
| S5 | Locally, records rebuilt under Haswell differ from the SkylakeX-built ones by ≥ 1e-10 somewhere (the switch is visible) | report |
| S6 | CI under Haswell: the exact class's largest move falls below 0.01× its tolerance (was 0.93×) | CI report |
| S7 | CI under Haswell: the residual class's largest move falls below 1e-11 (was 4.3e-10) | CI report |
No tolerance is widened this turn.

## Remaining scores (appended)
**Rec 1, second round:** **C8 LIT** (nper 8000 → 16000 moves the p 3 fold 6.7e-4). **C9 LIT** (at nper 8000 the verdicts are LIT · LIT · LIT · TIE).
**C10 DEAD**: the p 4 fold moved again, 8.813 → 8.704; its maximum is too flat to place to 0.1. C1, C2 LIT and C3, C4, C5 DEAD hold at nper 8000
too. The gate now runs the rebuild at nper 8000 with **C11 (accuracy, must pass)** and **C7 (the old step, must fail)**.
Converged operating point: **p 3, fold 10.418, P 0.999861, envelope 4.4e-6** (nper 1000 said 10.344, 0.999854, 8.0e-6).
**Rec 2, S5 DEAD:** records rebuilt under OPENBLAS_CORETYPE=Haswell are bit-identical to the committed ones (report: no number moved).
This machine was ALREADY on the Haswell kernel (the v0+18 fingerprint said so); CI's Intel runners default to SkylakeX, the AVX-512
kernel that disagrees with every other. So the records match the common kernel, and pinning Haswell in CI should close the gap. S6, S7: CI.
**Rec 3.** L79 · L80 · L81 **LIT** · L82 **PASS** (KnownBad22 2/2). Axioms: propext, Quot.sound (436 theorems).
**S6 LIT, S7 LIT** (CI run 49873284427, Intel Xeon 6975P-C, OPENBLAS Haswell kernel). CLEAN PASS with **0 tracked records rewritten**:
CI reproduced every record **bit-for-bit**. Exact class 0 (was 0.93×), residual class 0 (was 4.3e-10); report: no number moved (the one
2.00× line is the P4 self-test's planted fault). Every last-digit difference since v0+16 was the AVX-512 kernel.
