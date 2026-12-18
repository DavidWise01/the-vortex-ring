# v0+39 calls — written before any run (2026-12-17)

## Flags first
- **Rec 1's formula counts the steps twice.** κ is measured by nudging EVERY expm result by a relative δ and reading the operand move: κ = |Δoperand| / δ. That response already sums over every step that was nudged. Real round-off is a relative error of about ε·(1 + ‖A‖) per expm call (scaling-and-squaring grows it with the norm), so the third-term bound is **k·κ·ε·(1 + ‖A‖)**, not k·κ·ε·(N + ‖A‖). With N ~ 1e6, the second form would cover almost anything and test nothing. Both are reported; the first one decides.
- **Only the expm path gets nudged.** The hook (sim/nudge_site) wraps scipy.linalg.expm. The direct class is the expm family, so it is covered, except v0+10, which also steps through dot5 (‖H‖·Δt up to 2.5e6); its κ covers only its expm part. Named, not hidden.
- **The nudge is a fixed pseudo-random ±δ per element, seeded by call count**, so a run is reproducible and δ = 0 must be a no-op, bit for bit (known-bad K0).

## Calls
| id | call | confidence |
|---|---|---|
| K0 | KB: δ = 0 reproduces the double record bit for bit; δ = 1e-9 moves at least one operand in every direct-class scorer | high |
| K1 | κ is linear for most operands: D(1e-8) / D(1e-9) within a factor 2 of 10 for at least 80% of moving operands | medium |
| K2 | under k·κ·ε·(1 + ‖A‖) with k = 10, **at least half** of v0+38's 33 outside-law verdicts come back inside | medium |
| K3 | v0+18 E5 (the worst, 1.25e6 × its two-term bound) comes back inside | medium |
| K4 | rec 1's form k·κ·ε·(N + ‖A‖) covers all 33 (showing it tests nothing) | high |
| K5 | no measured LD drift in the direct class exceeds 10·κ·ε·(1 + ‖A‖) by more than 100× (the κ model is at least the right order) | medium |
| W1 | 32× long double vs double for v0+12, v0+13, v0+21: no verdict flips | high |
| W2 | their largest stake toward the bar stays under 0.1 | medium |
| W3 | measured long-double cost lands inside the stated ranges (v0+12 4–14 min, v0+13 8–28, v0+21 9–33) | medium |
| L137 | Lean: \|ΔP\| ≤ e and \|Δop\| ≤ κ·\|ΔP\| ⇒ \|Δop\| ≤ κ·e | high |
| L138 | Lean: two stages compose: κ₁ then κ₂ gives κ₁·κ₂·e | high |
| L139 | KnownBad40: "a small error in P means a small error in every answer read from it" (κ 1000, e 1, d 1000, claim d ≤ 10) and "two stages each with κ ≤ 10 give κ ≤ 10" (10 then 10 gives 100) | high |

## Scores (appended after the runs; the calls above are unedited)

| call | result | stamp |
|---|---|---|
| K0 | δ = 0 reproduces v0+18's double record bit for bit; δ = 1e-9 moves operands in 84 of 109 direct verdicts (every direct scorer moves) | LIT |
| K1 | linear (5 ≤ D(1e-8)/D(1e-9) ≤ 20) for **65 of 84 = 77%**, under the called 80%. The nonlinear ones jump, e.g. v0+12 G0 ×1012 and v0+14 A5 ×219 for a 10× nudge: discontinuous readings (thresholds, windows) | DEAD |
| K2 | the κ-bound 10·κ·ε·(1 + ‖A‖) covers **33 of 33**. Tightness (D_LD / bound): median 3.4e-3, worst 0.29, so the tightest case is within a factor of 4 of the bound | LIT |
| K3 | v0+18 E5: κ 1.46e6 · κ-bound 3.3e-2 · LD drift 1.75e-3 → covered, at 0.053 of the bound | LIT |
| K4 | rec 1's form covers 33 of 33, but **not because it is vacuous**: median tightness 1.6e-3, only ~2× looser, because ‖A‖ ≫ N in this class. My flag's reason was wrong (tombstone 056) | LIT (call) / flag DEAD |
| K5 | no LD drift exceeds 10·κ·ε·(1 + ‖A‖) at all (worst 0.29) | LIT |
| W1 | v0+12 and v0+13 at 32×: 27 verdicts, 0 flipped | LIT |
| W2 | largest stake toward the bar 8.3e-7 (v0+13 Q4) | LIT |
| W3 | long double at 32×: v0+12 300 s (5 min, range 4–14), v0+13 548 s (9.1 min, range 8–28). **v0+21 doesn't apply:** it never reads CUBIT_REFINE (fixed nper, its own internal step check), so its "32×" run equals its 1× run; it ran in 42 s | LIT for v0+12, v0+13 · v0+21 n/a |
| L137 | `Conditioning.bound_through` | LIT* |
| L138 | `Conditioning.compose`, plus `kappa_one` | LIT* |
| L139 | KnownBad40: errors=2, by-decide=2 (gate line 2an) | LIT* |

*LIT once the full gate passes.

## Observed and done (not called)
1. **Simulated round-off** (each expm call nudged by ε·(1 + ‖Aᵢ‖₁), CUBIT_NUDGE_NORM=1) predicts the long-double drift directly. D_sim / D_LD ranges from 0.087 to 640 across the 33; 10·D_sim covers 32 of 33 (median tightness 1.1e-2) and misses only v0+18 E5, by 10% (D_LD 1.75e-3 vs 10·D_sim 1.53e-3). It is tighter than the κ-bound but not safe at k = 10.
2. **The screen now carries κ** (drift-screen-v0p39.json): outside the two-term law 33 → outside once κ is in: **0**. The direct class keeps its measured status; κ explains why it sat outside.
3. **Only v0+21 ignores refinement.** Every other 32× run (12 scorers) differs from its 1× record, so v0+38's 32× claims stand. 32× unscreened now: v0+20, v0+10, v0+6b (29 verdicts), plus v0+21, which has no 32× to run.

GATE v0+39: PASS (233 verdict lines unchanged; 3b: 565 theorems, 0 axioms outside the basics; 2an 2/2; 4as: κ self-test PASS, κ-bound covers 33, 32x flipped 0). L137–L139 LIT* → LIT.

## v0+39b · after CI 50225493305 (dot-gate PASS, jobs A and B)
CPUs: Intel(R) Xeon(R) 6973P-C ;AMD EPYC 7763 64-Core Processor ; Gate line 4as reprinted the κ record (κ-bound covers 33) and the v0+12/v0+13 32× sweep (0 flipped) on both jobs, with the κ known-bad passing. The nudge and long-double sweeps ran only on this machine.
