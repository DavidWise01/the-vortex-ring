# Calls · analytical cubit · v0+19 · 2026-12-16 (appended; v0 to v0+18c untouched)

## Rec 1 · why the strongest line is 2π/Δ, then A1 on envelopes
Derivation, written before any run. The fold f shortens each middle gradient turn by f. During a turn, the off-resonant coupling g
(the gradient's singlet–triplet element against the upper singlet, gap Δ) leaks a first-order amplitude
a(τ) = (g/Δ)·(e^{iΔτ} − 1), so the population left behind goes as |a|² = 4(g/Δ)² sin²(Δτ/2) = 2(g/Δ)²(1 − cos Δτ).
With τ = τ₀ + f, that is a cosine in f with period **2π/Δ**. The two middle turns shrink together, so their relative phase
Δ(τ₁ − τ₂) doesn't depend on f, and their interference keeps the period 2π/Δ. A line at π/Δ needs the phase 2Δf, which only
appears in products of two first-order amplitudes, i.e. at **second order**: its height should go as the square of the first-order
line's. v0+14 assumed "k·Δ·f with k = 2" for the detour across both turns; that is the second-order term, not the leading one.

Test at ε_off −8000, −16000, −32000 (p 3, T_R 9, exact 3-level). Peak frequency from the FFT over ±4e-3 around round(fold, 3), refined by
parabolic interpolation between bins.
| id | call | scored by |
|----|------|-----------|
| D1 | The strongest line's frequency equals Δ/(2π) to within 3%, at all three ε_off (Δ = √(ε² + 8)) | v19 scorer |
| D2 | The π/Δ line goes as the SQUARE of the 2π/Δ line across ε_off: log-log slope 2 ± 0.5 | v19 scorer |
| D3 | KNOWN-BAD: predicting the strongest line at Δ/π (the v0+14 period) misses by > 30% at every ε_off | must make noise |
A1 refit. T_R 3, 6, 9, 12, 18, "soft" shape, ε_off −16000, as in v0+14, with envelopes instead of fits.
| A2 | The envelope power-law slope differs from A1 on fits (−4.12, rounded anchors) by more than 0.3 | v19 scorer |
| A3 | The envelope still falls with T_R: slope < −2 | v19 scorer |

## Rec 2 · pin Python and the image, measure how tight the residuals can go, and fix the tie rule's margin
Written now, before the next comparison: **the tie rule's margin is the ENVELOPE** (worst case). The rule asks "could this ΔP be the
wobble?", and the wobble an operator can meet anywhere in the fold's class is the envelope, not its average. rms·√2 is recorded beside it.
CI: `runs-on: ubuntu-24.04` (pinned image, glibc 2.39 as here) and Python 3.13 via setup-python. A new advisory report prints, for each
class, the largest |Δ| seen against the committed records.
| id | call | scored by |
|----|------|-----------|
| P1 | The fingerprint shows Python 3.13.x and glibc 2.39 on CI | CI log |
| P2 | With those pins, the residual class's largest CI move drops below 1e-12 absolute (from 1.6e-10) | CI report |
| P3 | Verdicts and the blocking value check still pass | CI |
| P4 | KNOWN-BAD: the report flags a leaf moved by 2× its class tolerance (self-test) | must make noise |

## Rec 3 · Lean: a fit's residual ignores a constant shift
| id | call | scored by |
|----|------|-----------|
| L71 | For any fit that adds (fit(P + Q) = fit P + fit Q) and reproduces constants, residual(P + c) = residual(P) | omega |
| L72 | Error budget: if P and the fit are each known to ±e, the residual is known to ±2e. Its own size doesn't enter | omega |
| L73 | Concrete: third differences (the residual of a quadratic on a grid) of i² + 7 and of i² vanish alike | decide |
| L74 | KNOWN-BAD (KnownBad20): "a residual is as exact as its own size": a residual of 10000 (1e-7 in units of 1e-11) with inputs at ±100 (1e-9) keeps its value, and its error is ≤ 10000/10⁹. Both FALSE | exactly 2 errors |

## Scores (appended after the runs; the calls above are untouched)
**Rec 1.** **D1 LIT**: the strongest line sits at Δ/2π to 0.1% at all three biases (1.001 · 1.001 · 1.000). The period of the first-order
leak per turn is right. **D2 DEAD**: the π/Δ line hardly changes across the biases (4.0e-7 → 4.8e-7) while the 2π/Δ line doubles;
log-log slope 0.22, not 2. It is **not** the square of the first-order line, so my "second order" story for it is wrong (tombstone 030).
An observation nobody asked about: the 2π/Δ line GROWS with |ε_off| (3.3e-6 → 7.8e-6), while the first-order formula (g/Δ)² would make
it shrink. The period is derived; the heights are not. **D3 PASS** (π/Δ misses by 50% at every bias).
**A2 DEAD**: on envelopes the T_R power law is −4.01, within 0.11 of A1's −4.12. The law survives the change of instrument.
**A3 LIT** (slope < −2).
**Rec 2.** Margin written in tests/floor.py before any comparison: `MARGIN = "envelope"`. P4 **PASS** locally (a residual moved 2× its
tolerance is reported at 2.00×). P1–P3: scored by CI. Also fixed: the workflow's own path filter named a file that doesn't exist.
**Rec 3.** L71 · L72 · L73 **LIT** · L74 **PASS** (KnownBad20: 2 errors, both by decide). Axioms: propext, Quot.sound (419 theorems).

## P1–P3 scored by CI (run 49861726149)
**P1 LIT.** The fingerprint shows Python 3.13.18 and glibc 2.39, the same as here, plus numpy 2.5.5, scipy 1.18.1 and OpenBLAS SkylakeX.
**P3 LIT.** Gate PASS, 201 verdicts identical, CLEAN PASS (20 records rewritten, blocking); P4 PASS in CI too.
**P2 DEAD.** With interpreter, libc, packages and BLAS kernel all matched, the residual class still moved **4.3e-10** (0.43× its
tolerance), more than before. The exact class came within **0.93×** of its limit (results-v0p13 fine16[111][1], 9.2e-10). So the cause
isn't the environment I pinned. The one difference left in the fingerprint is the core count (4 there, 2 here): a threaded BLAS splits
its sums by thread count, so it adds in a different order. That's the next thing to pin (OPENBLAS_NUM_THREADS=1), as a call.
The residual class can't be tightened yet, and the exact class has a thin margin. Both stay as declared.
