# Calls · analytical cubit · v0+18 · 2026-12-16 (appended; v0 to v0+17e untouched)

## Rec 1 · the ripple as an envelope
Measurand, defined before any run: the fold v is known to ±1e-3. Centre C = round(v, 3). Scan the whole class [C − 1e-3, C + 1e-3]
(about 10 ripple periods) with 2000 points, remove a quadratic, and report
- **envelope** = max |residual| (the worst wobble an operator anywhere in the fold's class can meet);
- **rms·√2** (the typical wobble).
The old 3-period fit is kept beside it, as a measured min..max over 11 anchors spaced 1e-4 apart. Schedules: p 1.5, 2, 3, 4, d3hann.
ε_off −16000, T_R 9, exact 3-level model.

| id | call | scored by |
|----|------|-----------|
| E1 | The envelope is anchor-stable: moving the class centre by ±5e-4 changes it by < 10% for p 2 and p 3 (the 3-period fit spread ×1.3 / ×2.4) | v18 scorer |
| E2 | Every 3-period-fit value lies at or below its envelope (a window can't see more than the whole class) | v18 scorer |
| E3 | The ordering holds on the envelope: p 2 < p 1.5 < p 3 < p 4, and d3hann > p 2 (the v0+16 and v0+17 verdicts) | v18 scorer |
| E4 | The envelope is within ×3 of the largest 3-period fit (a modulated ripple, not one spike) | v18 scorer |
| E5 | KNOWN-BAD: a 3-period fit at a single unrounded anchor, called "the amplitude", must differ from the envelope by > 20% for p 3 | must make noise |

## Rec 2 · pin the environment, fingerprint the runner
| id | call | scored by |
|----|------|-----------|
| R1 | CI with numpy==2.5.5, scipy==1.18.1 pinned passes the gate, verdicts and the blocking value check | CI |
| R2 | The CI log carries the runner's CPU model, flags, kernel, glibc and numpy's SIMD/BLAS report before the gate runs | CI log |
| R3 | KNOWN-BAD: the fingerprint step fails if the CPU model can't be read (tested locally with a stripped /proc path) | must make noise |

## Rec 3 · Lean: rounding agrees, except across a boundary
Model: rounding to precision q is the bucket x / q (ℕ, floor). Two machines' inputs x ≤ y.
| id | call | scored by |
|----|------|-----------|
| L66 | If no multiple of q lies in (x, y], i.e. y < (x / q + 1)·q, then x / q = y / q | Nat.div lemmas + omega |
| L67 | Corollary: if y − x < q and x mod q + (y − x) < q, the buckets agree | from L66 |
| L68 | A boundary between them breaks it: x / q < y / q whenever (x / q + 1)·q ≤ y | Nat lemma |
| L69 | Concrete: q 10: 13 and 18 agree (bucket 1); 19 and 20 differ by 1 and disagree | decide |
| L70 | KNOWN-BAD (KnownBad19): "rounding always makes machines agree": for all x, y < 30 with y − x < 10, x / 10 = y / 10. FALSE (19, 20). And "9 and 10 round alike". FALSE | exactly 2 errors |

## Second round (written after the first run, before the fix ran)
The first run used rms·√2 of each 3-period window as "the 3-period fit". The calls name the old **sinusoid fit** (curve_fit at period
π/Δ), so E2, E4 and E5 were scored on the wrong instrument; that run is discarded, not scored. It still showed something: rms·√2 came out
about 10× the recorded amplitudes (p 3: 7.0e-6 vs 9.5e-7). A spectrum of the residual over ±2e-3 (4000 points) puts the strongest line at
**frequency 2500 per unit f, half of 1/(π/Δ) = 5093**, i.e. period **2π/Δ**, with the π/Δ line 15× weaker (p 3: 6.9e-6 vs 4.5e-7).
The v0+14 instrument fits the **second harmonic**.
| id | call | scored by |
|----|------|-----------|
| E6 | The residual's strongest line has period 2π/Δ (within 10%), for p 2 and p 3, and it is ≥ 5× the π/Δ line | v18 scorer, FFT |
| E7 | The sinusoid fit at π/Δ (the recorded "amp") is < 1/3 of the envelope for p 3 (it measures the minor line) | v18 scorer |
| E8 | Every v0+14..v0+17 tie-rule verdict survives with the floor taken from the ENVELOPES (A_a + A_b), recomputed for the five schedules here | v18 scorer |
E2, E4 and E5 are re-scored with the real sinusoid fit.

## Scores (appended after the runs; the calls above are untouched)
**Rec 1.** E1 **LIT** (envelope moves 3.8% / 4.9% for p 2 / p 3 when the class centre moves ±5e-4; the 3-period fit spread ×1.4 / ×1.9 here).
E2 **LIT** (every sinusoid-fit value is 0.15–0.37 of its envelope). E3 **LIT** (p 2 1.6e-7 < p 1.5 3.3e-7 < Hann 4.7e-6 < p 3 8.0e-6
< p 4 1.7e-4). E4 **DEAD** (envelope is ×2.7 to ×6.6 the largest fit, not ≤ ×3). E5 **PASS** (one unrounded fit for p 3 is 90% under the envelope).
E6 **DEAD by its ratio, LIT by its period**: the strongest line sits at 0.98 of 1/(2π/Δ) for both, but it is ×4.1 the π/Δ line for p 2
(×15 for p 3), not ≥ ×5. E7 **LIT** (p 3: fit ≤ 1.2e-6, envelope 8.0e-6).
E8 **DEAD**, 3/4: p 3 over the old default (ΔP 4.8e-5 vs floor 8.4e-6), over p 2 (1.8e-5 vs 8.2e-6) and over Hann (1.1e-4 vs 1.3e-5) all
survive. **"P turns at p 4" becomes a TIE**: ΔP 7.3e-5 against a floor of 1.7e-4. The default p 3 stands. Tombstone 029.
**Rec 2.** R3 **PASS** locally (a cpuinfo without a model line fails). R1, R2: scored by CI.
**Rec 3.** L66 · L67 · L68 · L69 **LIT** · L70 **PASS** (KnownBad19: 2 errors, both by decide). Axioms: propext, Quot.sound (408 theorems).

## R1 · R2 scored by CI (run 49847719729)
**R2 LIT.** The log names the runner before the gate: Intel Xeon Platinum 8573C, 4 cores, avx512f; Linux 7.0 azure, **glibc 2.43**;
**Python 3.14.4**, numpy 2.5.5, scipy 1.18.1; OpenBLAS 0.3.34 SkylakeX kernel. (Here: glibc 2.39, Python 3.13.18.) R3 PASS in CI too.
**R1 DEAD.** Gate PASS, 196 verdicts identical, but the value check failed on results-v0p18: (a) E5's deliberately UNROUNDED fit moved
2.4%, which is the known-bad behaving as designed, filed under `fit` by mistake; (b) 20 envelope, rms and line values moved up to
1.6e-10 **absolute**, held to 1e-9 of themselves. A residual of P is only as exact as P (1e-9 absolute), not 1e-9 of its own 1e-7 size.
Pinning numpy and scipy did not pin Python or glibc; the fingerprint shows both differ.
## Second CI round · v0+18b (written before CI runs it)
| id | call | scored by |
|----|------|-----------|
| R4 | With residuals held to P's absolute precision (1e-9) and E5 declared "no digits", the next CI runner passes the value check | CI |
**R4 LIT** (CI run 49849604514). A different machine entirely: AMD EPYC 7763, no AVX-512, OpenBLAS Haswell kernel. Gate PASS, 196 verdicts
identical, CLEAN PASS (21 records rewritten, all inside their class, blocking). The date, fold +1% and undeclared-P self-tests all caught in CI.
