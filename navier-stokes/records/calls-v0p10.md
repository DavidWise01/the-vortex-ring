# Calls for v0+10 (2026-12-10), written before any code
## 1. Compiled solver
- C1 the C kernels reproduce the Python stepper to < 1e-12 after 20 steps (same scheme, not a new one). ~85%
- C2 at N = 192 the C-kernel stepper is ≥ 10× faster (the dense height transforms stay in BLAS). ~60%
- C3 known-bad: a C stencil with one wrong sign is caught by the C-vs-Python check. ~95%
## 2. Watch the sheet (static crowded grids, sheet thickness at t = 0.35, 0.40, 0.45)
- T1 at t = 0.35 the thickness converges (128 → 384 changes < 10%). ~65%
- T2 at t = 0.45 it does NOT: each refinement thins it by a factor that is not shrinking. ~55%
## 3. Regrid weighted by the swirl energy
Derivation: swirl energy E_s = Σ m²/μ with m = Γ r W (the amount) and μ = r³ W (the energy's weight). Build the
regrid as a transport plan in μ: each old cell's μ goes into new cells by overlap of CUMULATIVE μ (so every old
cell sends out all of its amount, and each new cell receives μ_new·κ, κ = Σμ_old/Σμ_new). Cauchy-Schwarz then gives
E_s,new ≤ κ·E_s,old exactly. κ is known before the regrid; the swirl energy can rise by at most κ − 1.
- E1 κ − 1 is tiny (< 1e-3) and the bound holds on every regrid. ~75%
- E2 the total is still exact. ~85%
- E3 the up-and-down energy gets NO such guarantee (its weight comes from a whole-can solve). ~90% (stated)
## Added BEFORE the regrid is built (after the profile, before any regrid code)
- E4 my recommendation's premise is suspect: the energy guarantee needs every new value to be a POSITIVE average of
  old ones (Cauchy-Schwarz), and positive averages lay fields down as steps — which is how v0+9 made fake sheets.
  Sharpness can be invented without adding energy. Call: the energy-weighted regrid keeps its bound on every regrid
  AND still makes fake sheets. ~70%

## SCORED after the runs (appended; calls above untouched). Raw logs: records/compiled_v0p10/
- C1 HIT: C kernels = Python stepper to 2.8e-16 (N = 32) and 1.3e-16 (N = 48) after 20 RK4 steps
- C2 MISS: 1.8× (Python 4.4-5.0 ms → C 2.5-2.6 ms per right-hand side at N = 192). The profile, taken BEFORE
  building, already said so: numpy was vectorised and the height transforms are BLAS. My "50×" recommendation was wrong
- C3 HIT: one flipped sign in the C build → 4.0e-4 difference, caught
- T1 HIT: sheet thickness at t = 0.35: 0.0109 / 0.0098 / 0.0092 / 0.0100 / 0.0103 on 128 / 192 / 256 / 384 / 512 — within ~10%
  (at t = 0.30: 0.0331 → 0.0271, settling; at t = 0.40: 0.0092 / 0.0076 / 0.0068 / 0.0065 / 0.0072 — settling, ±10%)
- T2 MISS: at t = 0.45 the thickness went 0.0086 / 0.0067 / 0.0057 / 0.0046 / 0.0046 — the last refinement did NOT thin it.
  Only 4-6 cells across, so AMBER, but it is the first time a refinement left the sheet unchanged that late
- PEAK at t = 0.45: 145.5 / 154.8 / 159.1 (256 / 384 / 512); steps 9.3 then 4.4 — shrinking. A three-point fit gives order
  ≈ 1.2 and a limit ≈ 170 (AMBER: three points, assumes the grids are already in their asymptotic range)
- E1 PARTIAL: the swirl bound held on every regrid of the moving run (and on 30 random grid pairs, worst ratio 0.66); κ − 1
  was 0.52% on the first regrid (grid shape changed) and 0 to 6 digits after. On coarse random pairs κ − 1 reached 17%:
  the two grids' energy weights differ by the missing half-cell at the outer wall
- E2 HIT: total exact on all 30 pairs and through the moving run
- E3 stated, holds: no guarantee for the up-and-down energy
- E4 HIT: the energy-weighted moving grid kept its bound AND still made a fake 1.9-cell sheet and ran ahead of every
  static grid at t = 0.3 (68.5 vs ≈ 62.5). Energy-safe is not sharpness-safe
