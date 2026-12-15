# Calls · analytical cubit · v0+4 · 2026-12-15 (appended; v0 to v0+3 untouched)

Designs: A = the arctan ramp (κ = 0.02, 27.8 long); C = the soft landing (T = 4). t = 1, ε_off = −4000, ΔB = 0.01.
Sensitivity function g(s) = J′(ε(s)) along ramp + hold + ramp. The half-swaps sit at J′ ≈ 1e-7 and drop out.

## Rec 1 · noise that changes during the pulse
Noise models, all with the SAME total rms σ = 0.1:
- QS: quasi-static (one value per pulse; as in v0+2/v0+3);
- 1/f: 15 Ornstein–Uhlenbeck processes with rates log-spaced from 1e-6 to 10 per time unit, equal variance each,
  so the spectrum goes as 1/f between those corners;
- FAST: one OU process with rate 10 (nearly white across the pulse).
Phase model: φ_err = ∫ [J(ε(s) + δ(s)) − J(ε(s))] ds, visibility = |⟨e^{iφ_err}⟩| (2000 trajectories).
Filter-function prediction (first order): Var = Σ_k σ_k² ∬ g(s) g(s′) e^{−γ_k |s − s′|}, visibility ≈ e^{−Var/2}.

Hand estimate, white limit: ∫g² is about 3.7 for A and 1.3 for C (QS uses (∫g)²: about 125 for A, 10 for C).

| id | call | scored by |
|----|------|-----------|
| M1 | QS phase model reproduces the five-level visibilities (A 0.563, C 0.907) within 0.03 | MC |
| M2 | 1/f: both visibilities rise above their QS values, and C still beats A by ≥ 0.15 | MC |
| M3 | FAST: both ≥ 0.99 (motional narrowing), and (1 − V_A)/(1 − V_C) = 3 ± 1 (the white-limit ratio of ∫g²) | MC |
| M4 | The filter-function prediction matches MC within 0.02 for 1/f and FAST | compare |
| M5 | KNOWN-BAD: noise drawn independently each time step (no correlation, fixed per-step σ) changes the answer by > 0.05 when dt halves; the OU discretisation changes it by < 0.005 | must make noise |
| M6 | Five-level spot check, 1/f, design C: contrast P(swap) − P(return) matches the phase model within 0.06 (24 trajectories) | five-level |

## Rec 2 · a voltage source with finite rise time
The source is a first-order low-pass: dε_actual/ds = (ε_cmd − ε_actual)/τ_rc. The command is ramp up, 3 units at 0,
ramp down, then a tail at ε_off of 10·τ_rc. Leak = upper charge state population at the end (ΔB = 0). S is computed
on the ACTUAL path. τ_rc ∈ {0.01, 0.1, 0.3, 1, 3}.

| id | call | scored by |
|----|------|-----------|
| F1 | The low-pass smooths A's hard stop, so A's leak FALLS as τ_rc grows | five-level |
| F2 | C beats A on smear S for every τ_rc ≤ 1 | integral |
| F3 | A matches C on leak by some τ_rc in [0.3, 3]: past that the soft landing's leak advantage is gone, and only the smear advantage remains | five-level |

## Rec 3 · Lean
| id | call | scored by |
|----|------|-----------|
| L13 | Total S_z (Z5) commutes with the full swap Hamiltonian, every integer t, e, d, b: all 25 entries of the commutator are 0 | simp + omega, split |
| L14 | Known-bad: "S_z commutes with a transverse field" and "S_z commutes with spin-flip tunnelling (a spin–orbit term)" are rejected | exactly 2 errors |

## Second round (written before ITS run), 2026-12-15
First-run defects, all mine:
- M5's known-bad was too weak to make noise: independent per-step draws at σ = 0.1 average away to nothing at either dt.
  Resized: independent draws at σ = 5 per step.
- F1–F3 are VOID, not scored. The leak was measured after a round trip with a hold, which is an interference number:
  it swings with the hold (C read 6.3e-4 here vs 5.6e-7 in v0+3). And at τ_rc = 3 the slow source swallowed C's
  command entirely: ε never left −4000, so "S = 0" meant no pulse at all.

Fair comparison: the SAME job. Every pulse is made to reach C's nominal phase area Φ* (mod 2π) by solving for the
hold. Leak is measured on a SINGLE pass: up-command plus settle (6τ_rc), upper charge-state population in the
instantaneous eigenbasis.

| id | call | scored by |
|----|------|-----------|
| M5b | KNOWN-BAD: independent per-step draws at σ = 5 move the visibility by > 0.05 when dt halves; OU moves it < 0.005 | must make noise |
| F4 | Single-pass leak: A's falls as τ_rc grows; C stays below A until a crossover τ* in [0.3, 3] | five-level |
| F5 | Same job: C's total smear S stays below A's for every τ_rc ≤ 1 | integral |
| F6 | KNOWN-BAD: τ_rc = 3 with C's command UNCHANGED (hold not re-solved) reaches < 50% of the target phase | must make noise |

## Scores (after all runs, appended)

| id | score | measured |
|----|-------|----------|
| M1 | LIT | QS phase model: A 0.539 (five-level 0.563), C 0.922 (five-level 0.907); both within 0.03 |
| M2 | LIT | 1/f: A 0.645 (up from 0.539), C 0.940 (up from 0.922); gap 0.295 |
| M3 | LIT | FAST: A 0.9964, C 0.9982; loss ratio 2.04 (call 3 ± 1) |
| M4 | LIT | filter function vs Monte Carlo: max 0.006 |
| M5 | **DEAD (instrument)** | the known-bad at σ = 0.1 per step stayed silent (0.9999 → 1.0000) |
| M5b | LIT (made noise) | independent draws at σ = 5: 0.712 → 0.846 when dt halves; OU: 0.9982 → 0.9982 |
| M6 | LIT | five-level, 1/f through the whole pulse, 24 paths: contrast 0.896 ± 0.014 vs phase model 0.908 |
| F1–F3 | **VOID** | measured with a round-trip leak (an interference number) and without checking the pulse still happened |
| F4 | **DEAD** | single-pass leak: C 2.0e-4 vs A 1.0e-4 at τ_rc = 0.01. C never beat A on leak, at any τ_rc. C's leak spikes to 1.1e-2 at τ_rc = 0.3, where the source's lag matches the ramp's own pace |
| F5 | LIT | same job (same target phase): total smear C 4.06 vs A 11.02 at τ_rc = 0.01; C stays below A to τ_rc = 3 (3.65 vs 9.26) |
| F6 | LIT (made noise) | τ_rc = 3 with C's command unchanged reaches 0.63% of the target phase |
| L13 | LIT | `sz_commutes`: all 25 commutator entries 0 for every integer t, e, d, b |
| L14 | LIT | KnownBad5: transverse field and spin-flip tunnelling both fail to commute, by decide |

## RETRACTION (v0+3 R3, leak half)
v0+3 stamped "soft landing: leak × 0.1" LIT. That leak was measured as a round trip with no hold, where leaked
amplitude can interfere back out. On a single pass (F4), the soft landing leaks 2.0e-4 against the arctan ramp's
1.0e-4. The leak half of R3 is RETRACTED. Its smear half stands (F5), and so do R5 and R6, which were whole-pulse
measurements.

Tally v0+4: 11 LIT, 2 DEAD (M5 instrument, F4), 3 VOID (F1–F3), 1 retraction (v0+3 R3 leak).
