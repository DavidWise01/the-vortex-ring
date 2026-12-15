# Calls · analytical cubit · v0+6 · 2026-12-15 (appended; v0 to v0+5 untouched)

Designs: A = arctan (κ 0.02); C6 = soft landing, T = 6 (the v0+5 default). t = 1, ε_off = −4000, ΔB = 0.01.
Swap hold for C6 = the same-job hold (reaches C4's target phase); return hold = swap hold + π/J_on.

## Rec 1 · recheck C6 against what it was claimed to beat
| id | call | scored by |
|----|------|-----------|
| K1 | Five-level whole pulse, C6: swap ≥ 0.98, return ≤ 0.02 | five-level |
| K2 | Frozen tilt noise σ 0.1 (phase model): C6 ≥ 0.88 and ≥ A + 0.25 | 2000 paths |
| K3 | 1/f tilt noise σ 0.1: C6 ≥ 0.90 and ≥ A + 0.25 | 2000 paths |
| K4 | Trap door (Bz 0.5, t_so 0.01): C6 leaks more than C4 (slower crossing) but ≤ 0.2 × A | five-level |

## Rec 2 · hyperfine (nuclear) fields
Each run draws a frozen random field in each dot, every component N(0, σ_hf²) (quasi-static over a pulse). They add to
the designed ΔB along z and to the uniform Bz = 0.5. Spins are written out fully (x, y, z on each electron), so the
transverse parts couple S(1,1) to T±.

Worked before any run:
- The z-difference jitters the gradient by σ_Δ = √2·σ_hf. The half-swaps (π/ΔB total) then turn by π(1 + δ/ΔB),
  so the swap loses about (π σ_Δ / (2ΔB))². At σ_hf = 0.001 that is ≈ 0.049; at 0.003, ≈ 0.4 (saturating).
  This happens in the half-swaps, which are the same for both ramps, so the ramp choice should NOT matter.
- The transverse difference opens the S–T− trap door with g² ≈ ⟨|δ⊥|²⟩/8 = 5e-7 at σ_hf = 0.001.
  Two Landau–Zener passages: A ≈ 1.4e-4, C6 ≈ 2.2e-5.

| id | call | scored by |
|----|------|-----------|
| H1 | σ_hf 0.001: mean swap loss ≈ 0.049 (within ×1.5), and A and C6 lose the same within 0.01 | 24 nuclear draws each |
| H2 | σ_hf 0.003: swap loss ≥ 0.25 for both; the ramp choice doesn't save it | 24 draws |
| H3 | σ_hf 0.001: mean leak to r, b: A ≈ 1.4e-4, C6 ≈ 2.2e-5 (each within ×3), ratio A/C6 ≥ 3 | 24 draws |
| H4 | KNOWN-BAD: z-only nuclear fields (no transverse part) leak < 1e-12 into r, b | must stay silent |

## Rec 3 · Lean
| id | call | scored by |
|----|------|-----------|
| L18 | For any integer A commuting with S_z (the 8 entries) and any v with S_z·v = 0, S_z·(Aⁿ·v) = 0 for EVERY n | induction on `closure_of_comm` |
| L19 | Corollary: under the full swap Hamiltonian, no number of steps puts weight on r or b | from `sz_commutes` |
| L20 | Known-bad: "one spin-flip-tunnel step keeps (0,2) inside" and "one gradient step leaves the singleton's T0-ward entry at 0" | exactly 2 errors |

## Second round (written before ITS run)
H1/H2 used 24 nuclear draws of a skewed quantity (sin² of a Gaussian angle): the mean's relative error is about ±30%.
My formula was also the small-angle one. The exact Gaussian average of the swap loss is
(1 − exp(−π² s²/2))/2 with s = √2·σ_hf/ΔB: 0.047 at σ_hf 0.001 and 0.294 at 0.003. Both ramps share the half-swaps,
so this is run on C6 only.

| id | call | scored by |
|----|------|-----------|
| H1b | σ_hf 0.001, 200 draws: loss within ×1.25 of 0.047 | five-level |
| H2b | σ_hf 0.003, 200 draws: loss within ×1.25 of 0.294 | five-level |

## Scores (after all runs, appended)

| id | score | measured |
|----|-------|----------|
| K1 | **DEAD** (by a hair) | C6 whole pulse at the phase-target hold: swap 0.9795, return 0.0202. The hold was computed, not scanned (v0+3's 0.983 / 0.017 came from the best of 9 scanned holds) |
| K2 | LIT | frozen tilt noise σ 0.1: C6 0.925, A 0.541 |
| K3 | LIT | 1/f σ 0.1: C6 0.945, A 0.657 |
| K4 | **DEAD** (first clause) | trap door: A 2.67e-3, C4 1.49e-4, C6 1.27e-4. C6 leaks LESS than C4, not more (two passages interfere; a crossing-speed rule of thumb ignores that). The ≤ 0.2 × A clause holds: 0.047 |
| H1 | **DEAD** as called | 24 draws: loss 0.024 vs my small-angle 0.049; too few draws of a skewed quantity |
| H2 | **DEAD** as called | 24 draws: 0.216 (call ≥ 0.25) |
| H1b | LIT | 200 draws: 0.0484 ± 0.0045 vs exact Gaussian average 0.0470 |
| H2b | LIT | 200 draws: 0.288 ± 0.021 vs 0.294 |
| H3 | LIT | hyperfine trap-door leak, σ 0.001: A 9.2e-5, C6 9.2e-6, ratio 10.0 (calls 1.4e-4 and 2.2e-5: both within ×3) |
| H4 | LIT (silent) | z-only nuclear fields: leak 1.5e-28 |
| L18 | LIT | `room_forever`: any n steps, by induction on closure_of_comm |
| L19 | LIT | `swap_never_reaches_rb`: every t, e, d, b, every n |
| L20 | LIT | KnownBad7: 2 errors by decide |

What the default (C6) now has, all measured at T = 6: single-pass leak, same-job smear, frozen and 1/f noise, the
spin–orbit trap door and the hyperfine trap door. What it does NOT fix: hyperfine jitter of the gradient, which hits
the half-swaps (identical for both ramps): 4.7% swap loss at σ_hf = 0.1·ΔB, 29% at 0.3·ΔB.
Tally: 9 LIT, 4 DEAD (K1, K4, H1, H2), the last two superseded by H1b/H2b.
