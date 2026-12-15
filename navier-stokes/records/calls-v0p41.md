# Calls v0+41 (2026-12-15) — the honest scheme at N = 384 (C), cells across the sheet, Arakawa skew for any N
Written BEFORE the long runs (only the N = 48, t = 0.3 code-to-code smoke check had been run: C = JS to ~1e-15).
Honest scheme = full WENO5, η by Arakawa + limited correction, width weights only (= equal weights on the uniform grid), multigrid.

Sheet thickness, defined before measuring: at t = 0.82 find the corner of largest |η|; along r and along z through it, the full
width at half that maximum (linear interpolation between corners); the sheet's thickness δ = the smaller of the two; cells across
the sheet = δ / (local cell size in that direction).

| id | call | scored | stamp |
|----|------|--------|-------|
| P1 | C port of arakawa+ and width weights = JS to < 1e-9 (N = 48, t = 0.3, uniform and focused; gate) | uniform 3.6e-16, focused 1.5e-15 (gate 44; flux-form known-bad 5.6e-3) | LIT |
| P2 | C and JS agree on E(0.82) at N = 96 uniform to < 1e-9 (the v0+40 JS run) | 4.9e-16 (and 192 uniform 1.4e-15, focused 0) | LIT |
| H1 | uniform N = 384: E(0.82) between the 192 value (0.9469) and 0.98 | 0.97298 | LIT |
| H2 | the 192 → 384 energy gap is smaller than the 96 → 192 gap by ≥ 1.5× (first sign of the asymptotic range) | gaps 0.0422 → 0.0261: ×1.62 | LIT |
| H3 | 0 energy step-ups at N = 384 | 0 (456.8 s CPU in C) | LIT |
| T1 | the sheet at t = 0.82 is resolved by fewer than 4 cells at N = 96 on both grids | uniform 2.2 cells, focused 3.6 | LIT |
| T2 | the thickness δ keeps shrinking with N (it is set by the grid, not yet by the flow): δ(384) < δ(192) < δ(96) on the uniform grid | δ 0.0225 → 0.0144 → 0.0113 (cells across 2.2 → 2.8 → 4.3) | LIT |
| T3 | the focused grid puts more cells across the sheet than the uniform grid at the same N | N = 96: 3.6 vs 2.2; N = 192: 10.2 vs 2.8 | LIT |
| G1 | Lean: Arakawa's J⁺⁺ sum is ψ-skew… (no: v0+40 showed J⁺⁺ alone is NOT ψ-skew) — so: the full three-form sum is ψ-skew and η-skew on an N×N interior for EVERY N, by a pairing argument | ArakawaAnyN.skew_p, skew_e for every n (pairing into 12 shifted classes; box-sum shift lemmas) | LIT |

## Scored (after the runs)
P1 P2 H1 H2 H3 T1 T2 T3 G1 LIT  →  9 LIT, 0 DEAD.
- [nobody asked] the right target. With ν = 0 the exact flow keeps ALL its energy, so the converged E(0.82) is 1, not some
  unknown. The LOSS 1 − E on the uniform grid: 0.0953 (96) → 0.0531 (192) → 0.0270 (384), each halving of the cell taking it down
  ×1.79 then ×1.97. That is first-order convergence of the loss to zero, reached between 192 and 384. The v0+40 "orders 0.2–0.4"
  were orders of E's differences without knowing where E was going; with the limit known, the loss is converging like h.
- The sheet: uniform δ 0.0225 / 0.0144 / 0.0113 — still shrinking, 2.2 / 2.8 / 4.3 cells across. The focused grid gives 3.6 cells
  at N = 96 and 10.2 at N = 192, but at 192 its δ (0.0121) came out WIDER than at 96 (0.0087), with a much higher peak: at 192 the
  focused grid's sheet may be close to the flow's own thickness, or have split; one FWHM through one point cannot tell which.
- C at N = 192: uniform 51 s, focused 179 s (JS 93 s / 330 s); N = 384 uniform 457 s.
