# v0+40 calls — written before any run (2026-12-18)

## Flags first
- **Rec 2 can't run as stated.** The simulated-rounding nudge (sim/nudge_site, v0+39) wraps only scipy.linalg.expm. The law class's measured drifts come from dot5 scorers (v0+5 S1, v0+7 P1, v0+9, v0+3 R2/R4, v0+4 F4) and closed forms (v0's ladder). The simulator never touches them, so its D_sim there would be 0 and k_sim = D_meas / D_sim undefined. Fix, done before calibrating: the nudge also wraps **dot5.step**, scaling each element of the returned state by (1 ± ε·c·(1 + ‖H‖₁·|Δt|)). v0's closed forms (numpy eig/eigh, no step) still can't be reached. They're named as unreachable, not dropped.
- **"How big a nudge crosses the jump" uses the norm-weighted nudge.** Each expm call gets c·ε·(1 + ‖Aᵢ‖), so c = 1 is rounding-sized and c is directly "how many times rounding". Ladder c ∈ {1, 10, 100, 1e3, 1e4, 1e5} (c = 1 is v0+39's run, reused). A jump is "crossed" at the first c where the operand's move is ≥ 20× its move at c/10 (a 10× nudge giving a ≥ 20× move is superlinear) and reaches at least half its largest move on the ladder. If the move is 0 at every c below some c₀ and nonzero at c₀, the jump is crossed at c₀. **Safe if c* ≥ 10**: rounding (c = 1) is at least a factor 10 short of the jump.

## Calls
| id | call | confidence |
|---|---|---|
| J1 | every one of the 19 jumping verdicts gets a crossing point c* (or "not crossed by 1e5") | high |
| J2 | **at least 15 of 19** are safe (c* ≥ 10, or never crossed) | medium |
| J3 | none of the 19 is crossed at c = 1 (rounding-sized), so no jump is within rounding's reach | medium |
| J4 | KB: a planted operand that jumps at c = 1 is reported unsafe; one that moves 0 until c = 100 is reported safe with c* = 100 | high |
| S1 | with dot5.step nudged too, D_sim > 0 for every law-class measured drift except v0's closed forms (A1, A2, A4, A6) | high |
| S2 | the calibrated k_sim (smallest power of 10 with D_meas ≤ k_sim·D_sim for every reachable law case) is **≤ 100** | medium |
| S3 | with that k_sim, simulated rounding covers all 33 direct-class outside-law verdicts (v0+18 E5 included; it needed 11.4×) | medium |
| S4 | KB: a planted law case with D_meas = 1e3·D_sim makes calibration refuse k ≤ 100 | high |
| L140 | Lean: a threshold reading r(x) = [x ≥ t] keeps its value under any change c with \|c\| < \|x − t\| | high |
| L141 | Lean: the same for strict r(x) = [x > t] | high |
| L142 | KnownBad41: "a reading that moved 0 under a small nudge can't move under a slightly bigger one" (x 10, t 12, c 1 then 2) and "distance ≥ the nudge is enough" (x 10, t 12, c 2 lands on the threshold) | high |

## Scores (appended after the runs; the calls above are unedited)

| call | result | stamp |
|---|---|---|
| J1 | all 19 jumping verdicts have a recorded crossing (the verdict-level c_flip; the shape rule's c* kept as a description) | LIT |
| J2 | **19 of 19 safe**: none flips below c = 1000 (v0+17 K1 at 1e3, v0+20 H6 at 1e4, five at 1e5, twelve never). Closest without flipping: v0+16 W1 at 0.44 toward its bar at c = 10 and 0.83 at c = 100; v0+17 K2 0.38 at c = 10 | LIT |
| J3 | no verdict flips at c = 1. Operand-level, though, v0+18 E1 (13% of its plateau) and v0+21 C5 (at its plateau) are already in their jumpy regime at rounding size | LIT (verdicts) |
| J4 | self-test: flip at c = 1 → c_flip 1 (unsafe); flip from c = 100 → 100; no flip → none | LIT |
| — | **the rule written in flag 2 died** before scoring: it read operand shape and rated E1 and C5, the two verdicts most inside the jumpy regime, "never crossed". Tombstone 057; replaced by c_flip | DEAD (definition) |
| S1 | reached 6 of 12 law cases. Unreached: v0's closed forms (A1, A2, A4, A6), as called, **and v0+21b S2, S3**, which I never put in the simulator runs. The call missed them | DEAD |
| S2 | **k_sim = 1000** (need 585): v0+5 S1 drifts 585× its simulated rounding. The other reachable cases: v0+7 P1 5.7, v0+4 F4 1.2, v0+3 R2 0.45, R4 0.11, v0+9 0.002 | DEAD |
| S3 | with k_sim = 1000, simulated rounding covers 33 of 33 outside-law verdicts; **k = 100 already covers all 33** (rec 2's question) | LIT |
| S4 | self-test: a law case 1e3 × its D_sim refuses every k ≤ 100 | LIT |
| L140 | `Jump.ge_above`, `ge_below` | LIT* |
| L141 | `Jump.gt_above`, `gt_below`; the first draft of gt_above concluded a tautology and the linter caught it | LIT* |
| L142 | KnownBad41: errors=2, by-decide=2 (gate line 2ao) | LIT* |

*LIT once the full gate passes.

## Observed and done (not called)
1. **Why v0+5 S1 is 585×.** The simulator draws a random sign per element per step, so its errors add like √N. v0+32 showed S1's real round-off leans one way and adds like N (Lean L-numbers from v0+32; KnownBad: "the total stays within √N·ε"). 585² ≈ 3.4e5, the right order for S1's step count at 32×. A random-sign simulator underestimates exactly the verdicts whose rounding is correlated. Fix: a same-sign mode, as recommendation 1 for v0+41.
2. **dot5.step is nudged now too** (sim/nudge_site): δ = 0 still bit-identical, checked on a known state before any run.
3. **Style list 12 drawn** (list 11 finished at rubber-stamp print): oscilloscope phosphor trace, millefiori glass, Rorschach inkblot, illuminated initial, felt letter board, Spirograph hypotrochoid, Fair Isle knitting, aerial farmland patchwork.

GATE v0+40: PASS (233 verdict lines unchanged; 3b: 574 theorems, 0 axioms outside the basics; 2ao 2/2; 4at: jump/sim self-test PASS, no flip at c = 1, k_sim covers 33). L140–L142 LIT* → LIT.

## v0+40b · after CI 50305439542 (dot-gate PASS, jobs A and B)
CPUs: AMD EPYC 9V45 96-Core Processor ;Intel(R) Xeon(R) 6975P-C ; Gate line 4at reprinted the jump ladder (no flip at c = 1) and the calibrated simulator (k_sim 1000, covers 33) on both jobs, with its known-bad passing. The ladder and calibration runs themselves ran only on this machine.
