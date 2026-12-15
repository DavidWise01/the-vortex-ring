# Calls · analytical cubit · v0 · 2026-12-15

READ (my derivation, AMBER until he confirms):
- `1x1x{[(CccC)]}x1x1`: x is the tensor product and 1 a one-state slot, so 1⊗1⊗V⊗1⊗1 = V. Only the middle matters.
- `CccC`, mirror-symmetric: dot, electron, electron, dot. Two electrons in a double quantum dot.
- The shells: `( )` the electron pair, `[ ]` the dots, `{ }` the field around them.
- `{{r,g,b,singleton}}`: V has 4 states and splits 3 + 1. Three move with a magnetic field: r, g, b = T+, T0, T−. One cannot see a uniform field at all: the singlet.
- The quantum dot's own colour (r, g, b by size) is checked too, with the closed-form particle-in-a-box (Brus) energy.

Written BEFORE the runs. A7's numbers came from a hand estimate made before any code existed.

| id | call | scored by |
|----|------|-----------|
| A1 | Exchange J·S1·S2 splits the 4 states exactly 3 + 1: J/4 (three times) and −3J/4 (once) | numeric eigenvalues vs formula, 1000 random J, max error < 1e-12 |
| A2 | Mirror (swap the two electrons): the three are +1 (palindrome kind), the one is −1 | exact |
| A3 | Uniform field B: T± move by ±B, while T0 and the singlet do not move at all | formula vs numeric, 1000 random (J, B), < 1e-12 |
| A4 | A field difference ΔB between the dots mixes singlet and T0. Closed form: levels −J/4 ± ½√(J²+ΔB²); singlet→T0 probability (ΔB²/(J²+ΔB²))·sin²(½√(J²+ΔB²)·t) | vs a numeric matrix exponential, 200 random cases, < 1e-10 |
| A5 | Uniform field NOISE (Gaussian σ): singlet–T0 coherence stays exactly 1; T+–T− coherence decays as exp(−2σ²t²) | vs a Gauss–Hermite average (60 nodes), < 1e-10 |
| A6 | KNOWN-BAD: gradient noise (ΔB jitters, J = 0) DOES decay singlet–T0 coherence, as exp(−σ²t²/2) | must fall below 0.5 at σt = 2 (must make noise) |
| A7 | Dot colour by size (CdSe, Brus closed form): red 620 nm diameter in [5, 8] nm; green 530 nm in [3.5, 5.5]; blue 460 nm in [2.5, 4.5]; blue smallest | quadratic in 1/R, exact roots |
| A8 | KNOWN-BAD: drop the confinement term (bulk crystal) and NO size reaches r, g or b | no positive root for any of the three (must make noise) |
| L1 | Lean: 4·S1·S2 sends each of the three to itself (×1) and the singlet to −3× itself | `decide` over integers |
| L2 | Lean: the total-spin field operator kills the singlet and T0 and doubles T+. The swap fixes the three and flips the singlet. `CccC` reversed is `CccC` | `decide` |
| L3 | Lean known-bad: "the singlet is mirror-symmetric" and "T+ is blind to a uniform field" are both rejected | exactly 2 errors |

## Scores (after the runs, appended)

| id | score | measured |
|----|-------|----------|
| A1 | LIT | 3 + 1 split, max error 4.4e-16 |
| A2 | LIT | T+, T0, T− give +1 under mirror; singlet −1 (first run FAILED on an exact float compare, an instrument bug; fixed with tolerance 1e-12) |
| A3 | LIT | max error 4.4e-16; T0 and singlet field shift exactly 0 |
| A4 | LIT | 1.8e-15 after the fix. The first run gave error 2.5: the simulator used ΔB·(S1z−S2z), the formula (ΔB/2)(S1z−S2z) with ΔB = B_left − B_right. Caught by this call's own control |
| A5 | LIT | singlet–T0 coherence 1.000000000000000 under uniform noise; T±: exp(−2σ²t²) to 2.7e-16 |
| A6 | LIT (made noise) | gradient noise, σt = 2: 0.135335 = e⁻² |
| A7 | LIT for the call · AMBER against the world | diameters r 6.700, g 4.600, b 3.705 nm, all inside the call. This closed form is known to over-predict confinement in small dots, so real blue CdSe dots are smaller than this says |
| A8 | LIT (made noise) | without confinement, no size reaches any of r, g or b |
| L1 | LIT | `three_up`, `one_down` |
| L2 | LIT | `singlet_blind`, `t0_blind`, `tp_sees`, `tm_sees`, `three_mirror`, `singlet_flips`, `split`, `cccc_palindrome` |
| L3 | LIT | 2 errors, both `decide` proving the claim false |

Tally: 11 LIT (A7 AMBER against real dots), 0 DEAD. Controls caught 2 instrument bugs (A2, A4).
