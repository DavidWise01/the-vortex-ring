# Calls · analytical cubit · v0+5 · 2026-12-15 (appended; v0 to v0+4 untouched)

## Rec 1 · spin–orbit in the five-level model
Model: spin-flip tunnelling t_so couples S(0,2) to r = T+ and b = T− (the term Lean named in v0+4). Uniform field Bz
puts r at +Bz and b at −Bz. Leak = P(r) + P(b) at the end of a whole swap pulse (A: B4d settings, swap hold;
C: soft landing T = 4, swap hold).

Worked before any run:
- Bz = 0: r and b sit at 0, the dressed singlet near −J. Leak is off-resonant, so it scales as t_so².
- Bz = 0.5: b at −0.5 is crossed by the dressed singlet where J(ε) = 0.5, i.e. ε = J − 2t²/J = −3.5. That is the S–T−
  anticrossing. Its gap is 2g, with g = t_so × (S(0,2) weight of the dressed singlet there, 0.333). The crossing
  speed v = J′(ε)·dε/ds is 0.045 for A and 0.44 for C. Landau–Zener per passage: P = 1 − exp(−2πg²/v).
  At t_so = 0.01 that gives A ≈ 1.5e-3 and C ≈ 1.6e-4 per passage.

| id | call | scored by |
|----|------|-----------|
| S1 | Bz = 0: leak ∝ t_so², log-log slope 2.0 ± 0.2 over t_so 0.003 to 0.1, both designs | fit |
| S2 | Bz = 0.5, t_so = 0.01: A leaks MORE than C (the slow crosser follows the anticrossing), ratio A/C ≥ 3 | five-level |
| S3 | Bz = 0.5, t_so = 0.01: A's leak within ×3 of 2 × the Landau–Zener single-passage estimate (≈ 3e-3); C's within ×3 of ≈ 3e-4 | compare |
| S4 | KNOWN-BAD: t_so = 0 gives leak < 1e-12 at any Bz (the room is closed without spin–orbit) | must stay silent where the others are loud |

## Rec 2 · a longer soft landing
Single-pass leak at arrival (no source filter): C(T) for T in 4, 6, 8, 12, 16, 24; A as reference.
Same-job smear: total S for a pulse reaching the target phase.

| id | call | scored by |
|----|------|-----------|
| T1 | C's single-pass leak falls below A's by T* in [6, 12] | five-level |
| T2 | At T*, C's same-job smear is < 0.7 × A's | integral |
| T3 | Round corner: at T*, a source with τ_rc = 0.05 keeps C's leak below A's | five-level |

## Rec 3 · Lean
| id | call | scored by |
|----|------|-----------|
| L15 | For ANY integer 5×5 matrix A that commutes with S_z and ANY v with S_z·v = 0, S_z·(A·v) = 0 | omega/simp from the commutator entries |
| L16 | v0+3's `block_closed` re-derived as a corollary: `sz_commutes` + L15, no row-by-row work | Lean |
| L17 | Known-bad: L15's conclusion for spin-flip tunnelling (it does not commute), and "S_z·v = 0 forces v = 0" | exactly 2 errors |

## Scores (after the runs, appended)

| id | score | measured |
|----|-------|----------|
| S1 | **DEAD** | slopes A 2.22, C 1.80 over 0.003 to 0.1. Over 0.003 to 0.03 alone: A 2.00/2.06, C 1.99/1.97; it is t_so = 0.1 that breaks the square law. My range was too wide |
| S2 | LIT | Bz 0.5, t_so 0.01: A leaks 2.31e-3, C 1.49e-4, ratio 15.6. The slow crosser follows the S–T− anticrossing; the soft landing jumps it. Swap P(g) unhurt: 0.984 / 0.983 |
| S3 | LIT | 2 × Landau–Zener: A 3.1e-3 (sim 2.3e-3), C 3.2e-4 (sim 1.5e-4); both within ×3, crossing at ε = −3.5, S(0,2) weight 0.333 |
| S4 | LIT (silent where it must be) | t_so = 0: leak 8e-37 at Bz 0 and 0.5 |
| T1 | LIT | single-pass leak below A's (1.0e-4) first at T = 6: 4.6e-5. Then 1.4e-5 (8), 2.8e-6 (12), 1.8e-7 (24) |
| T2 | LIT | same-job smear at T = 6: 3.94 vs A 11.02 (ratio 0.36), lower even than T = 4's 4.06 |
| T3 | LIT | τ_rc = 0.05 at T = 6: C 2.7e-5 vs A 9.8e-5 |
| L15 | LIT | `closure_of_comm`: any integer A with the 8 needed commutator entries 0, any v with S_z·v = 0 ⇒ S_z·(A·v) = 0 |
| L16 | LIT | `block_closed_from_sz`: v0+3's row-by-row block_closed, re-derived from sz_commutes |
| L17 | LIT | KnownBad6: both rejected by decide |

Tally: 9 LIT, 1 DEAD (S1). The new default ramp is the soft landing at T = 6: it beats the old ramp on single-pass leak and same-job smear.
The slow-noise (v0+4) and S–T− crossing (S2) wins were measured at T = 4; they are NOT yet checked at T = 6.
