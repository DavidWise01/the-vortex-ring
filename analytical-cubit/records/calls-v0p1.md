# Calls · analytical cubit · v0+1 · 2026-12-15 (appended; v0 untouched)

HIS CORRECTION: "its a 5 implict r.g.b. blakc/white around 1".
MY READING (AMBER, his to confirm): 5 = 4 around 1, the quincunx. The four outer `1` slots of
`1x1x{[(CccC)]}x1x1` are r, g, b and black/white. The centre, `{[(CccC)]}`, is the 1: the singleton S(1,1),
one electron per dot, in the singlet.
- r, g, b = T+, T0, T− (as in v0).
- black/white = S(0,2): both electrons crowd into ONE dot, so one dot goes dark (black, empty) and the other
  is full (white, two). This is the fifth level of the standard two-electron double-dot model.
- It is also the exchange switch. Tunnelling t couples S(1,1) to S(0,2), and detuning ε moves S(0,2):
  far away = J off (black), near = J on (white).

My own recommendation 2 was WRONG as worded: exchange alone cannot swap the singleton into g, because S is an
eigenstate of J. The gradient ΔB does the swap; J sets a phase. Calls below test the corrected version.

Units: t = 1, ħ = 1. ε_off = −400, ε_on = 0, ΔB = 0.1.

| id | call | scored by |
|----|------|-----------|
| B1 | 5-level model: singlet exchange J(ε) = ε/2 + √(ε²/4 + 2t²) exactly; the three triplets don't depend on ε | numeric eigenvalues vs formula, 200 random (ε, t), < 1e-10 |
| B2 | The switch: J_off ≈ 2t²/|ε| = 0.005, J_on = √2 t; on/off ratio > 250 | formula |
| B3 | J off, ΔB on, for time π/ΔB: P(S → T0) ≥ 0.99 in the full 5-level run, smooth ramps included | step-by-step integration |
| B4 | Ramsey: ΔB half-swap, J pulse of area φ, ΔB half-swap. P(T0) follows cos²(φ/2) within 0.05 at J_on/ΔB ≈ 14 | 9 values of φ |
| B5 | Smooth ε ramps (rise 20/t) leak < 1e-3 into the upper charge state | integration |
| B6 | KNOWN-BAD: an instant ε step leaks > 0.1 | must make noise |
| B7 | KNOWN-BAD: tunnelling off (t = 0): J stays 0 at every ε, so the switch is dead and every φ gives the same P | spread of P over φ < 1e-6 (must make noise as a flat line) |
| L4 | Lean: the uniform field commutes with the pair's energy (4×4, integers) and with the 5-level tunnelling and detuning matrix for ALL integer t, ε | decide / omega; axioms propext/Quot.sound at most |
| L5 | Lean: the gradient does NOT commute with exchange. That is why it is the one handle that reaches the singleton | decide |
| L6 | Lean known-bad: "the gradient commutes with exchange" and "the field counts the (0,2) singlet as spin up" are rejected | exactly 2 errors |

## Added after the first runs (written before THEIR runs), 2026-12-15

First-run defects, all in my instrument: (1) the tanh ramp stopped about 1 short of its end and jumped the rest at the
anticrossing, leaking 5.5%; (2) the instant-step known-bad had zero hold time, so it could not leak; (3) B7 as called
cannot hold, because hold time also turns the state under ΔB. B4 still missed (0.55) after the ramp fix.

| id | call | scored by |
|----|------|-----------|
| B4c | The 5-level run equals a 2-level {S, T0} model driven by the same J(ε(s)), with coupling (ΔB/2)·⟨S(1,1)|dressed S⟩. So B4's miss is the gradient turning the state during the 120-unit ramps, not leakage | max \|P5 − P2\| < 1e-3 over the 9 pulse areas |
| B4b | Short ramps (6 units), ε_off = −4000, ΔB = 0.01: P(T0) follows cos²(φ/2) within 0.05 | 9 values of φ |
| B7b | Dead switch shown properly: with t = 0, "pulse on" and "pulse off" give the same P (< 1e-9); with t = 1 they differ (> 0.1) | known-bad (designed after B7 died; ran together with this note) |

## Third round (written before ITS run), 2026-12-15

B4c measured 5.9e-3 (> 1e-3 called): DEAD as called, though it does pin B4's 0.55 miss on the gradient turning the
state during the ramps. B4b measured deviation 0.30 with leak 0.40: DEAD. A cosine ramp from −4000 in 6 units
crosses the anticrossing far too fast. My parameter choice was the fault.

| id | call | scored by |
|----|------|-----------|
| B4d | Constant-adiabaticity ramp: dε/ds = κ(ε² + 8t²), so ε(s) = √8·t·tan(linear in s), κ = 0.02. ε_off = −4000, ΔB = 0.01. P(T0) follows cos²(φ/2) within 0.05, and leak < 1e-3 | 9 values of φ |

## Scores (after all runs, appended)

| id | score | measured |
|----|-------|----------|
| B1 | LIT | 5 levels vs closed form, 7.1e-15 |
| B2 | LIT | J_off 0.005000, J_on 1.414214, ratio 282.8 |
| B3 | LIT | P(S → T0) = 0.997502 with J off, ΔB on, time π/ΔB (the swap itself) |
| B4 | **DEAD** | deviation 0.552: the 120-unit ramps let ΔB turn the state |
| B4c | **DEAD as called** (cause supported) | 5-level vs 2-level 5.9e-3, > 1e-3 called; well under B4's 0.55 |
| B4b | **DEAD** | cosine ramp too fast at the anticrossing: leak 0.40, deviation 0.30 |
| B4d | **DEAD** | constant-adiabaticity ramp: leak 2.0e-4 (held), deviation 0.073 (> 0.05). One fitted phase offset (+0.146 rad) brings every row within 0.0019: AMBER, a calibration |
| B5 | LIT | smooth-ramp leak 1.98e-5 (after the ramp-endpoint fix) |
| B6 | LIT (made noise) | instant step leaks 0.459 (after giving it a hold time) |
| B7 | **DEAD** (call mis-specified) | hold time turns the state under ΔB; spread 0.117 |
| B7b | LIT (made noise) | dead switch: on vs off differ by 0; alive: 0.711 |
| rec 2 | LIT | the chosen pulse area swaps: hold 2.221 → P(T0) 0.9864; hold 0 → 0.0117 |
| L4 | LIT | `uniform_commutes_exchange` (decide); `uniform_commutes_switch` for ALL integers t, e (simp) |
| L5 | LIT | `gradient_does_not_commute`, `gradient_turns_singlet_to_t0` |
| L6 | LIT | KnownBad2: 2 errors, both by decide |

Tally v0+1: 10 LIT, 5 DEAD (B4, B4b, B4c, B4d, B7). Instrument bugs caught by controls: 2 (tanh endpoint jump,
zero-hold known-bad). Faults caught by a person: 1 (my rec 2 wording: exchange cannot swap the singleton).
