# Calls · analytical cubit · v0+13 · 2026-12-15 (appended; v0 to v0+12 untouched)
All folds use the robust estimator (quadratic vertex within ±10 of the grid maximum, 2-unit grid).

## Rec 1 · test the mixed term directly (2×2)
| id | call | scored by |
|----|------|-----------|
| X1 | Non-adiabatic shift ON, turn hum OFF: the fold equals the shift-OFF, hum-OFF fold within ±0.3 (the shift alone doesn't move it) | 2×2 |
| X2 | Both of those land at 6.39 ± 0.5 (the push-only value) | 2×2 |
| X3 | The shift's effect with the hum ON (fold with shift − fold without) is ≥ 1.5 (it acts only through the hum) | 2×2 |
| X4 | KNOWN-BAD: shift ×10 with the hum ON must move the fold by more than 5 (the shift is visible when it can act) | must make noise |

## Rec 2 · the ripple's source
Hypothesis, stated before any scan: each ramp leaves a small amplitude in the UPPER singlet. During the gradient turn before the next
ramp, it precesses at the singlet splitting Δ = √(ε² + 8t²) relative to the lower singlet, and the next ramp brings it back. Each middle
turn is shortened by f, so P(f) oscillates in f with period **2π/Δ** (−4000: 1.571e-3; −16000: 3.927e-4). The 0.25-step "ripple" is
that fast oscillation, aliased.
Method: micro-scans of the exact 3-level model (identical to the five-level, v0+12 G0b), 200 points spanning ≈ 6 periods around f = 27.5
(−4000) and f = 12.15 (−16000); period from a sinusoid fit.

| id | call | scored by |
|----|------|-----------|
| Q1 | The micro-scan period = 2π/Δ within 10%, at −4000 | 3-level |
| Q2 | The same at −16000 | 3-level |
| Q3 | Aliasing: the 0.25-grid ripple rms at −4000 (3.0e-5) equals the micro-scan oscillation amplitude / √2 within 40% | 3-level |
| Q4 | Ripple rms at −16000 within ×2 of −4000's (the leak is the same, ≈ 1e-4) | 3-level |
| Q5 | KNOWN-BAD: the same micro-scan of the plain 2×2 model (no upper singlet at all) must show NO oscillation (amplitude < 1e-7) | must make noise |

## Rec 3 · Lean: either cause off, the mixed term vanishes
| id | call | scored by |
|----|------|-----------|
| L45 | cross(a, 0) = 0 and cross(0, a) = 0 for every integer vector | simp/omega |
| L46 | mixed(p, 0, p′, 0) = 0 (hum off) and mixed(0, h, 0, h′) = 0 (push off), for all vectors | from L45 |
| L47 | Corollary: with the hum off, cross(p + 0, p′ + 0) = cross(p, p′): only the push's own term survives | from L46 + cross_split |
| L48 | KNOWN-BAD: the mixed term vanishes when only ONE slot's hum is zero; and cross(a, a) is nonzero. Both FALSE | exactly 2 errors |

## Second round (written after Q1/Q2 came back at exactly half, before this ran)
Q1 and Q2 both measured a period of exactly 0.500 × 2π/Δ. The phase grows at 2Δ per unit of fold. Revised reading: the oscillating path
stays in the upper singlet across BOTH middle turns (the π-turn and the 2π-turn, each shortened by f), so 2f of turn time.
| id | call | scored by |
|----|------|-----------|
| Q6 | Shorten ONLY the middle π-turn by f (the 2π-turn and both outer turns uncut): the period becomes 2π/Δ (ratio 1.00 ± 0.1) | 3-level |
| Q7 | Shorten ONLY the outer turns (f/2 each, middle uncut): no oscillation at 2π/Δ or π/Δ above 10% of Q1's amplitude (outer turns lie outside every ramp-to-ramp path) | 3-level |

## Scores (appended after the runs)
| id | score | measured |
|----|-------|----------|
| X1 | LIT | hum OFF: shift on 6.63 vs off 6.40 (+0.23, within ±0.3) |
| X2 | LIT | both near push-only 6.39 |
| X3 | LIT | hum ON: shift on 27.38 vs off 25.38 (+2.00). The shift acts almost only through the hum: **the mixed term, tested directly** |
| X4 | PASS | shift ×10 with hum on: 44.27, made noise |
| Q1 | DEAD | −4000: period 7.854e-4 = **0.500** × 2π/Δ |
| Q2 | DEAD | −16000: period 1.964e-4 = **0.500** × 2π/Δ |
| Q3 | LIT | aliasing: the 0.25-grid rms 2.95e-5 vs micro amplitude/√2 2.83e-5 (ratio 1.04) |
| Q4 | LIT | ripple rms −16000 1.80e-5 vs −4000 2.95e-5 (0.61×) |
| Q5 | PASS | plain 2×2, no upper singlet: residual 8.4e-16, made noise |
| Q6 | LIT | only the π-turn cut: period = 2π/Δ (ratio 1.003) |
| Q7 | LIT | only the outer turns cut: no oscillation (8.7e-12) |
| L45–L47 | LIT | cross with zero; mixed_hum_off, mixed_push_off; hum_off_only_push; propext / Quot.sound only |
| L48 | PASS | KnownBad14: one slot is enough ✗, self-cross nonzero ✗ |

**The ripple, explained:** each ramp leaves a small amplitude in the upper singlet. It rides across the two middle gradient turns (the
π-turn and the 2π-turn, between consecutive ramps), precessing at Δ = √(ε² + 8t²), and interferes back. Shortening both middle turns by f
gives phase 2Δf, hence period π/Δ. The 0.25-step "ripple" is that oscillation, aliased.
**Noise floor (stated from now on):** P comparisons are meaningful only above the ripple amplitude, **4.0e-5 at ε_off −4000 and 2.4e-5 at
−16000**. Under this floor, v0+12 D3 (gain 3.7e-5 from −16000 to −32000) is noise, and the default rule's pick of −16000 stands.
