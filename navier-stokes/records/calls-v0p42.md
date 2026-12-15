# Calls v0+42 (2026-12-15) — the sheet profiled across, focused N = 384, what one limited face can do
Written BEFORE the focused N = 384 run was launched and before any profile was taken.

Profile, defined first: at t = 0.82 take the corner of largest |η|; the sheet's normal there is the eigenvector of the larger
|eigenvalue| of the Hessian of |η| (finite differences on the actual grid); sample η along that normal ±0.06 (bilinear on the grid);
count separate peaks (local maxima of |η| ≥ 25% of the profile maximum, separated by a dip below 70% of the smaller); thickness =
the full width at half maximum of the main peak along the normal.

FLAG (on the recommendation, before proving anything): "can't create energy on a single face" is not true in the solver's energy.
The correction's face term is 2F(ef − c)(ψ_b − ψ_a); writing 2(ef − c) = s·(η_a − η_b) (s ∈ [−1, 1] for any bounded face value,
s = 1 fully upwind), it is F·s·(η_a − η_b)(ψ_b − ψ_a), and nothing ties the sign of ψ_b − ψ_a to η_a − η_b at one face. What IS
true face by face is the same term in the η² norm (ψ replaced by η): −F·s·(η_a − η_b)², which is ≤ 0 whenever F·s ≥ 0 — i.e. the
face value leans upwind. MC can lean downwind (s < 0 when its slope ratio φ > 1). Lean proves those three statements (W1–W3) and the
solver counts how often each case happens (F1–F2).

| id | call | scored | stamp |
|----|------|--------|-------|
| R1 | focused N = 192: the profile across the sheet has ONE peak (not split) | one peak at 192 — but two at 96 (0.011 apart) and two again at 384 (0.010 apart) | LIT |
| R2 | focused: the normal thickness at 192 is within 25% of the one at 96 (thickness stopped changing) | no: FWHM 0.0065 → 0.0117 (+80%); then 0.0117 → 0.0102 at 384 (−13%) | DEAD |
| R3 | uniform: the normal thickness keeps shrinking 96 → 192 → 384 (still grid-set) | no: 0.0208 → 0.0108 → 0.0105 — it stopped (−3% from 192 to 384) | DEAD |
| N1 | focused N = 384: loss 1 − E falls by ≥ 1.6× from 192 (0.0593) | loss 0.1007 → 0.0593 → 0.0314: ÷1.70 then ÷1.89 | LIT |
| N2 | focused N = 384: normal thickness within 25% of the N = 192 value | 0.0102 vs 0.0117 (−13%) | LIT |
| N3 | focused N = 384: 0 energy step-ups | 0 (1561 s CPU) | LIT |
| F1 | some faces DO add energy in the solver's ψη energy at every step (focused 96, arakawa+ WENO5): > 10% of active faces | focused 96: energy-positive faces at every one of 1246 steps, 48% of active faces on average (uniform 41%) | LIT |
| F2 | in the η² sense fewer faces are positive (only the downwind-leaning ones): < half of F1's fraction | no: 41% η²-positive (uniform 37%) — far more downwind-leaning faces than called. By size, positive face terms total 52% (focused) / 64% (uniform) of the negative ones | DEAD |
| W1 | Lean: η²-norm face term = −F·s·d² ≤ 0 whenever F·s ≥ 0 (any F, s, d) | OneFace.enstrophy_face | LIT |
| W2 | Lean: in the ψη energy a single face can be positive even fully upwind (explicit numbers) | OneFace.energy_face_can_add | LIT |
| W3 | Lean: an MC-type face value with slope ratio φ ∈ [0, 2] has s = 1 − φ: it leans downwind exactly when φ > 1 | OneFace.mc_lean + mc_downwind | LIT |

## Scored (after the runs)
R1 N1 N2 N3 F1 W1 W2 W3 LIT · R2 R3 F2 DEAD  →  8 LIT, 3 DEAD.
- The sheet's thickness has stopped being set by the grid at the finest resolutions, on BOTH grids: the half-maximum width along the
  normal is 0.0108 / 0.0105 (uniform 192 / 384) and 0.0117 / 0.0102 (focused 192 / 384). The flow's own thickness at t = 0.82 is about
  0.010–0.012. The uniform grid resolves it with 3 cells at 384; the focused grid with 7 at 192 and 14 at 384.
- [nobody asked] the "split" question has an answer, but not the one asked: at the finest grids the profile across the sheet has TWO
  peaks about 0.010–0.014 apart (uniform 192, 384; focused 384) — a double layer. Focused 192 reads one peak, focused 96 two that are
  probably the coarse grid's own wiggle (1.6 cells across). The meter cannot resolve two sheets closer than ~1.2 widths (gate 45
  known-bad), so "one" at 192 is not proof of one.
- Focused grid loss halves per halving too (÷1.70, ÷1.89): first-order convergence on both grids, 0 step-ups at every N.
- Face counts: about half of all active faces add energy at any step, and well over a third add η²; the sum is what damps. The Lean
  flag on the recommendation (W1–W3) is what the counts show.
