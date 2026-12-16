# Calls · analytical cubit · v0+9 · 2026-12-15 (appended; v0 to v0+8 untouched)
Price measured before writing: one five-level BB1 run = 0.7 s. A 20-node average = 14 s/eval, so the tuner's objective uses
an 8-node Gauss–Hermite average (5.6 s/eval, ≤ 60 evals). SCORING stays on the scorer's 20-node average: the tuner
never sees the numbers it is judged by.

## Rec 1 · tune on the field-averaged loss
Objective: mean over δ (8 nodes) of 1 − P(swap). Start: the untuned holds. Nelder–Mead, ≤ 60 evaluations.

| id | call | scored by |
|----|------|-----------|
| T1 | Averaged tune: 20-node recovery > 96.4% AND P(δ=0) ≥ 0.994 (the acceptance rule as given) | five-level, 20-node |
| T2 | It moves the holds by < 0.3 rad of exchange phase each (a small correction, still BB1, unlike B4's 2.2 rad) | recorded holds |
| T3 | KNOWN-BAD: the 8-node objective, run on B4's one-point holds, must report a loss WORSE than plain (it sees what B4's tuner could not) | must make noise |

## Rec 2 · fold the exchange-time gradient turn into the gradient turns
The gradient keeps turning the state during each exchange pulse, mostly on the ramps, where J is still small. Fold: each
exchange pulse donates f/2 of gradient time to the x-turn before it and f/2 to the one after (those turns are SHORTENED).
So the four x-turns shrink by f/2, f, f, f/2. Holds unchanged (untuned).

| id | call | scored by |
|----|------|-----------|
| F1 | Scan f over 0 to 14 in steps of 0.5 at δ = 0: the best f lifts P(swap) to ≥ 0.999 | five-level |
| F2 | The best f lies between 2 and 12 (between one ramp's worth and two) | scan |
| F3 | At the best f, 20-node recovery stays ≥ 96% (the fold is not bought with robustness) | five-level, 20-node |
| F4 | KNOWN-BAD: fold the wrong way (LENGTHEN by the best f): P(δ=0) must fall below the untuned 0.9944 | must make noise |

## Rec 3 · Lean: cancellation for every θ, symbolically
Formal symbols: θ, and the products π·cos φ and π·sin φ kept as atoms (integers stand for their coefficients). In the
toggling frame the turns are θ along x̂, then π, 2π, π along n_φ, n_−φ, n_φ.

| id | call | scored by |
|----|------|-----------|
| L28 | The turn list's coefficients, computed: x error = 1·θ + 4·(π cos φ), y error = 0·(π sin φ) | decide |
| L29 | For EVERY integer θ, p, c with 4·(p·c) = −θ: θ + p·c + 2·(p·c) + p·c = 0 (BB1's φ = arccos(−θ/4π)) | omega, no extra axioms |
| L30 | For EVERY p, s: p·s + 2·(−(p·s)) + p·s = 0 (y cancels with no condition) | omega |
| L31 | KNOWN-BAD: the relation 2π cos φ = −θ also cancels; the 2π turn along +φ also cancels y. Both FALSE | exactly 2 errors |

## Second round (written after the first fold scan, before its extension)
The 0..14 scan rose almost linearly, from 0.9944 to 0.9981, and was still rising at its edge. The extra turn is bigger than "one to two ramps". Each
x-turn's length is about π/ΔB = 314, so a fold of tens of units is still a ~10% trim.

| id | call | scored by |
|----|------|-----------|
| F1b | Scan f over 0 to 60 (step 2), then refine: a peak exists inside the range, with P(δ=0) ≥ 0.999 | five-level |
| F2b | The peak sits where the four trims together remove about the shortfall angle: 3·f·ΔB ≈ 2·√0.0056 ≈ 0.15 rad, so f ≈ 5, within ×4 (so 1.25 ≤ f ≤ 20) | scan |

## Scores (appended after the runs)
| id | score | measured |
|----|-------|----------|
| T1 | LIT (by a hair) | averaged tune: P(δ=0) 0.9995, recovery 96.43% vs untuned 96.41%. The real gain: total field-averaged failure 0.00734 → 0.00219 (−70%) |
| T2 | DEAD | shifts −0.79, −0.58, −0.71 rad, not < 0.3. Big moves like B4's, but this time robustness was kept: the objective guarded it. Hit its 60-eval cap |
| T3 | PASS | the 8-node objective scores B4's holds at 0.134 > 0.048: it sees what the one-point tuner could not |
| F1 | DEAD | 0..14 scan: best 0.9981 at its edge |
| F2 | DEAD | the best f was pinned to the scan edge, outside [2, 12] |
| F1b | LIT | wide scan peak f = 28.75: P(δ=0) 0.99930 |
| F2b | DEAD | f = 28.75 vs estimate 5: the trims remove 0.86 rad to fix a 0.15 rad shortfall. Most of the extra turn is NOT along x |
| F3 | LIT | folded: recovery 96.2%, total averaged failure 0.00253 (−66%) |
| F4 | PASS | lengthening by f: P(δ=0) 0.9793, made noise |
| L28–L30 | LIT | coeffs, x_cancels, y_cancels, x_cancels_prod: propext / Quot.sound only |
| L31 | PASS | KnownBad10 rejected, 2/2 by decide |
Control catch: the fast gate's F0 guard failed live when KnownBad10 existed but wasn't in the list.
Head to head: averaged tune (6.3 min, needs a field model) 0.00219 · fold (30 s, needs no field model) 0.00253 · untuned 0.00734.
