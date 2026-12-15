# Calls · analytical cubit · v0+3 · 2026-12-15 (appended; v0 to v0+2 untouched)

Setup: t = 1, ε_off = −4000, ΔB = 0.01, J_on = √2. Ramps are written in u, where ε = √8·t·tan u, u from −π/2 to 0.

## Rec 1 · shape the ramp
Worked before any run. Noise sensitivity per unit of u is (1 + sin u)/(2κ√8·t). The part with ε < −3 (u < −0.815)
holds 0.070 of the total 0.571, i.e. 12%. So making ONLY the far part steep can cut the smear by at most ~12%.
The leak, I believe, comes mostly from the ramp's LANDING: it reaches ε = 0, the narrowest gap, still moving, and stops.

Leak metric for all designs: ramp up then straight back down (no hold, ΔB = 0); population left in the upper
charge state. Smear metric: S = ∫ J′(ε(s)) ds over both ramps.

| id | call | scored by |
|----|------|-----------|
| R1 | Design B (far part, u < −0.815, traversed 10× faster; near part unchanged): S_B ≥ 0.88·S_A | S |
| R2 | Design B's leak stays within 2× of design A's (A = the v0+1/v0+2 arctan ramp, κ = 0.02) | five-level runs |
| R3 | Design C (u(x) = u0·(1 − sin(πx/2)), landing with zero speed at ε = 0), duration chosen as the shortest whose leak ≤ A's: S_C < 0.7·S_A | scan of durations |
| R4 | KNOWN-BAD: a ramp that is fast everywhere (κ = 0.5 arctan) leaks > 10× A | must make noise |

## Rec 2 · the last 0.017 rad
The no-fit formula F (v0+2) already treats J_off exactly in the half-swaps, so "second order in J_off/ΔB" is already in
it. The next term is the gradient's second-order shift of the S–T0 splitting during the ramps:
δ2 = ∫ [√(J² + (cΔB)²) − J] ds, taken only where J ≥ 10·cΔB (where the expansion holds).

| id | call | scored by |
|----|------|-----------|
| O1 | δ2 lies in [0.002, 0.008] rad (estimate 0.005) | integral |
| O2 | Adding δ2 to F moves its implied offset to [0.130, 0.140]: rec 2 does NOT close the gap to 0.146 | fit |
| O3 | The exact 2-level dressed integration (same pulses) implies 0.146 ± 0.003. That places the remainder in the band where J ≈ ΔB, which F treats as instantaneous | fit |

## Rec 3 · Lean
| id | call | scored by |
|----|------|-----------|
| L10 | The full swap Hamiltonian (tunnelling t, tilt e, gradient d, uniform field b; all integers) never moves weight into r or b from a state with none there: the subspace {S(1,1), T0, S(0,2)} is closed | simp, every t, e, d, b, every integer vector |
| L11 | The full Hamiltonian at d = b = 0 equals the v0+1 switch H5 entry by entry | rfl ×25 |
| L12 | Known-bad: "a transverse uniform field keeps g inside" and "the gradient leaves the singleton alone" are rejected | exactly 2 errors |

## Added after the first run (written before ITS run)
Design C looked too good to report from the leak metric alone (one-tenth the smear AND one-tenth the leak of A).
Check it inside a whole pulse, gradient on, the way B4d was run.

| id | call | scored by |
|----|------|-----------|
| R5 | Design C, T = 4 (leak 5.6e-7), full pulse: the five-level swap peak over 9 holds ≥ 0.98, return ≤ 0.02 | five-level runs |
| R6 | Same pulse under tilt noise σ = 0.1: visibility ≥ 0.90 (design A gave 0.563) | 24-node noise average of the dressed 2-level run, which tracks five-level to < 5e-3 |

## Scores (after the runs, appended)

| id | score | measured |
|----|-------|----------|
| R1 | LIT | S_B / S_A = 0.890: steepening only the far part saved 11%, inside the 12% bound worked out before the run |
| R2 | **DEAD** | B's leak is 3.1× A's (call ≤ 2×): the kink where the two speeds meet leaks |
| R3 | LIT | zero-speed landing, T = 2: S = 1.056 (0.105 × A) at leak 4e-5 (A: 4.1e-4). T = 4: S 2.11, leak 5.6e-7 |
| R4 | LIT (made noise) | fast everywhere (κ = 0.5): leak 0.278, 678× A |
| R5 | LIT | design C (T = 4) in a whole five-level pulse: swap 0.9828, return 0.0169 |
| R6 | LIT, rescored | visibility at σ = 0.1: 0.907 five-level (9 holds × 12 nodes); A gave 0.563. The first scoring used the 2-level shortcut, which drifts 3.7e-2 from five-level on this fast ramp; its premise failed, so it was redone in full |
| O1 | LIT | second-order gradient shift over the ramps: 0.00515 rad |
| O2 | LIT | F + δ2 implies +0.134 (from +0.129) and matches the rows to 6.4e-3: rec 2 does NOT close the gap, as called |
| O3 | **DEAD** | the exact 2-level dressed run implies +0.136, not 0.146 ± 0.003. The remaining ~0.010 rad is between the 2-level reduction and the five-level model (P differs by 4.8e-3), not in the J ≈ ΔB band |
| L10 | LIT | `block_closed`: every integer t, e, d, b and every integer state with no r, b part |
| L11 | LIT | `extends_switch`: 25 entries by rfl |
| L12 | LIT | KnownBad4: 2 errors by decide; plus `transverse_spares_singlet` (the singleton survives even a transverse field) |

Tally: 9 LIT, 2 DEAD (R2, O3). Controls caught 1 (the 2-level shortcut's premise on fast ramps).
Note on the offset: a P-level gap of 5e-3 near a fringe's steep side reads as ~0.01 rad of fitted offset. The offset fit
magnifies small model differences, and the P-level agreement (6.4e-3 with no fit) is the better number to quote.
