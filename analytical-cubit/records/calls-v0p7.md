# Calls · analytical cubit · v0+7 · 2026-12-15 (appended; v0 to v0+6 untouched)

## STOP on my own recommendation 1
"Split the gradient swap and flip the sense midway" cannot work. The nuclear z-difference δ adds to the designed
gradient ΔB on the SAME generator (σx in the {S, T0} block). It is a rotation-RATE error, collinear with the control.
Flipping the gradient midway undoes the wanted rotation along with the error: the swap becomes the identity.
An echo cancels errors that anticommute with the flip (a detuning during free precession), not errors along the flip.
The right tool is a composite pulse that corrects a fractional rate error ε = δ/ΔB: BB1. Target Rx(π) is followed by
R_φ(π) R_3φ(2π) R_φ(π), with φ = arccos(−1/4) = 104.48°. Each R_φ is an x-rotation framed by exchange z-rotations
Rz(±φ).

Model for rec 1: the {S, T0} block. x-rotations run at rate ΔB + δ; exchange z-rotations are IDEAL (instantaneous,
exact) — an AMBER modelling choice, since v0+5/v0+6 show exchange pulses can be made clean. δ ~ N(0, 2σ_hf²), frozen
per run; averaged by 40-node Gauss–Hermite (exact for this 1-D average).

| id | call | scored by |
|----|------|-----------|
| E0 | The plain swap Rx(π) reproduces the v0+6 loss: (1 − e^{−π²s²/2})/2 = 0.047 at σ_hf = 0.1·ΔB | quadrature |
| E1 | KNOWN-BAD: "flip the sense midway" (Rx(π/2) then R−x(π/2)) gives P(swap) < 1e-12 at δ = 0: it kills the swap | must make noise |
| E2 | BB1 recovers ≥ 95% of the 0.047 loss at σ_hf = 0.1·ΔB (loss ≤ 2.4e-3) | quadrature |
| E3 | BB1 at σ_hf = 0.3·ΔB: loss ≤ 0.06 (plain 0.294) | quadrature |
| E4 | Cost: BB1's x-rotation time is 5× the plain swap's (5π/ΔB vs π/ΔB) | exact |
| E5 | With the residual hum J_off = 0.0005 left on during all x-rotations (uncompensated), BB1's loss at σ_hf = 0.1·ΔB rises into [0.003, 0.05] | quadrature |

## Rec 2 · scan the hold
| id | call | scored by |
|----|------|-----------|
| P1 | C6 whole five-level pulse, hold scanned in steps of (2π/J_on)/64 around the computed hold: best swap ≥ 0.98 and best return ≤ 0.02 | five-level |

## Rec 3 · Lean
| id | call | scored by |
|----|------|-----------|
| L21 | Echo algebra: for every integer diagonal error F = diag(p, q), X·F·X·F = (p·q)·I. A static error that is the same in both halves becomes a pure scalar (a global phase) | every integer p, q |
| L22 | ... and the flip and the error trade places: X·F·X = diag(q, p) | every integer p, q |
| L23 | Known-bad: "an error that commutes with the flip (F = [[1,1],[1,1]]) is also cancelled" and "an error that changes between halves is still cancelled" are both rejected | exactly 2 errors |

## Scores (after the runs, appended)

| id | score | measured |
|----|-------|----------|
| E0 | LIT | plain swap loss 0.046991 = exact 0.046991 |
| E1 | LIT (made noise) | flip-the-sense-midway: P(swap) 3.7e-33. It kills the swap, as worked out before the run |
| E2 | LIT | BB1 at σ_hf = 0.1·ΔB: loss 8.5e-4 (plain 0.047): 98.2% recovered |
| E3 | **DEAD** | BB1 at 0.3·ΔB: 0.110 (call ≤ 0.06; plain 0.294). BB1 is built for small errors; at 0.3 the higher orders are no longer small |
| E4 | LIT | x-rotation time ×5 (314 → 1571) |
| E5 | LIT | with the hum J_off on and uncompensated: BB1 0.0041 (plain 0.0494). Still 92% recovered |
| P1 | LIT | fine scan: best swap 0.9997 at hold 1.753 (computed 1.545); best return 0.0000. v0+3's 0.983 / 0.017 came from 9 coarse holds, so its limit was the scan, not the physics |
| L21 | LIT | `echo_scalar`: X·F·X·F = (p·q)·I for every integer p, q |
| L22 | LIT | `flip_swaps`: X·F·X = diag(q, p) |
| L23 | LIT | KnownBad8: an error collinear with the flip is NOT cancelled; an error that drifts between halves is NOT cancelled |

Tally: 9 LIT, 1 DEAD (E3). Control caught 1: the gate had overwritten the v0+6 200-draw record again (the v0+6
scorer wrote a fresh file); it now merges. Person caught 1: my rec 1 as worded (flip midway) could not work.
Model note (AMBER): rec 1 runs in the {S, T0} block with ideal instantaneous exchange z-rotations.
