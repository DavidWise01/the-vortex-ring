# v0+41 calls — written before any run (2026-12-18)

## Flags first
- **"Every step leans the same way" has two readings, and one of them is blind.** (a) all signs +1: every element scaled by (1 + δ) each step. That is a pure rescale of the state, and a peak POSITION read off a normalised curve (v0+5 S1) can't see it. (b) a FIXED sign pattern: random ± per element, drawn once per array shape and reused at every step. Each element leans consistently, but not as a rescale. Mode (b), "fixed", is the one calibrated; mode (a), "plus", runs on v0+5 only, as a diagnostic.
- **v0+16 W1 has no flip point to locate.** On v0+40's ladder it never flipped. Its stake toward the bar was 0.44 at c = 10, 0.83 at c = 100, then 0 at c = 1e4 and 1e5: it approached its bar and then moved away. So for W1 the fill records its closest approach between 100 and 1000, not a flip. v0+17 K1 does flip (between 100 and 1000) and gets bracketed to a factor ≤ 2 with c ∈ {200, 300, 500}.

## Calls
| id | call | confidence |
|---|---|---|
| F1 | fixed-sign mode brings v0+5 S1's real/simulated ratio from 585 to **under 10** | medium |
| F2 | the fixed-sign k_sim (smallest power of 10 covering every reachable law case) is ≤ 10 | medium |
| F3 | plus mode moves v0+5 S1 by less than 1/10 of what fixed mode does (a rescale can't move a normalised peak) | medium |
| F4 | fixed-sign simulation still covers all 33 outside-law direct verdicts at its k_sim | medium |
| F5 | KB: fixed mode run twice is bit-identical (the pattern is seeded, not drawn fresh); random and fixed differ | high |
| E1 | v0+17 K1 flips between 100 and 1000 at a bracket no wider than 2× (consecutive points of 100, 200, 300, 500, 1000) | high |
| E2 | v0+16 W1 never flips in 200–500 either; its largest stake toward the bar there stays under 1 | medium |
| L143 | Lean: if each of N errors is ≥ e, their sum is ≥ N·e | high |
| L144 | Lean: if each is ≤ e in size, the sum is ≤ N·e (the matching upper bound, any signs) | high |
| L145 | KnownBad42: "random signs bound biased rounding" (4 errors of +1: sum 4, the √N bound says 2) and "the sum of same-sign errors is at most the largest one" (1 + 1 + 1 vs 1) | high |

## Scores (appended after the runs; the calls above are unedited)

| call | result | stamp |
|---|---|---|
| F1 | fixed-sign mode brings v0+5 S1 from 585 to **223**, not under 10 | DEAD |
| F2 | fixed-sign k_sim = **1000** (need 223), same as random | DEAD |
| F3 | plus mode moves S1 by **0.37** of fixed mode, not under 1/10: the rescale isn't blind to S1 | DEAD |
| F4 | fixed-sign simulation covers only **23 of 33** outside-law verdicts at k = 1000 (worst: v0+18 E1, real 4.6e6 × simulated). Random signs covered all 33 at k = 100 | DEAD |
| F5 | self-test: fixed run twice is bit-identical; random and plus differ from fixed; phase keeps the norm and fixed doesn't | LIT |
| E1 | v0+17 K1 held at 300, flipped at 500: bracket **(300, 500], 1.67×**. Its stake is linear in c (0.31, 0.63, 0.94, 1.57, 3.15 at 100…1000), so the edge sits near c ≈ 317. K1 is a dial here, not a switch | LIT |
| E2 | v0+16 W1 never flips at 200, 300 or 500; stake toward its bar 0.00, 0.33, 0.00 (largest on the whole ladder 0.83 at c = 100). W1 moves erratically, like a real switch | LIT |
| L143 | `Biased.sum_ge` | LIT* |
| L144 | `Biased.sum_le`, plus `exact` (both bounds meet for errors exactly e) | LIT* |
| L145 | KnownBad42: errors=2, by-decide=2 (gate line 2ap) | LIT* |

*LIT once the full gate passes.

## Observed and done (not called)
1. **The phase hypothesis, tested and dead the same turn.** Every earlier mode multiplies by a real (1 + δ·s), so it only changes magnitudes. A constant rounding error in an eigenvalue would instead be a frequency error: the same phase each step. Phase mode (exp(i·δ·s), fixed pattern) brings S1 to **254**, still far from 10. v0+7 P1 under phase: 0.48. Tombstone 061.
2. **So no per-step nudge of size ε·(1 + ‖H‖·Δt) reaches S1.** Random 585, plus 600, phase 254, fixed 223. The real per-step error for S1 must be about 200 to 600 times that size. The best remaining read (AMBER, not run): an eigensolver's eigenvector error grows like ε·‖H‖ / gap, and S1 is a peak position on a resonance, where two levels nearly cross and the gap is small. Recommendation 1 for v0+42: log the smallest eigenvalue gap per step.
3. **Random and fixed signs fail in opposite places.** Random signs reach the jumpy expm-family verdicts (33 of 33 at k = 100) because each call kicks differently. Fixed signs overshoot the smooth law cases (v0+7 P1: real is 0.003× fixed) and barely touch the jumpy ones (23 of 33 even at k = 1000). No single mode is the simulator.
4. **The fixed-sign generator could produce "plus".** For a 2-element state the seeded pattern came out [+1, +1], so "fixed" was silently identical to the blind mode. Caught on the known input before any run; the generator now flips one sign whenever a pattern is all one sign.

GATE v0+41: PASS (233 verdict lines unchanged; 3b: 579 theorems, 0 axioms outside the basics; 2ap 2/2; 4au: sign-mode self-test PASS, K1 in (300, 500]). L143–L145 LIT* → LIT.

## v0+41b · after CI 50314980914 (dot-gate PASS, jobs A and B)
CPUs: AMD EPYC 7763 64-Core Processor ;Intel(R) Xeon(R) 6975P-C ; Gate line 4au reprinted the sign-mode record (v5 S1: 585 · 223 · 600 · 254) and K1's bracket on both jobs; the sign-mode known-bad (it runs the hook on a known state) passed there too. The simulator runs themselves ran only on this machine.
