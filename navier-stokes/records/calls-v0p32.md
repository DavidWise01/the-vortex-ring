# Calls v0+32 (2026-12-15) — a gentler focus, an error bar on the record, the sign of L
Written BEFORE any run. Gentle focus = half the crowding (A_r 6 → 3, A_z 5 → 2.2): coarsest cell 1.98× / 2.01× uniform (was
2.96× / 3.30×), finest cell ÷3.5 / ÷2.7 (was ÷4.4 / ÷3.3). Baselines at N = 192, t = 0.82: uniform E 0.9363 peak 128;
focused E 0.9411 peak 285. At t = 0.5: uniform peak 111, focused 187 (record 234).

| id | call | scored | stamp |
|----|------|--------|-------|
| J1 | gentle 192 energy at 0.82 > 0.9411 | 0.9429 (uniform 0.9363, focused 0.9411) | LIT (small) |
| J2 | gentle 192 peak at 0.5 between 111 and 187, nearer 187 | 173.8 | LIT |
| J3 | gentle 96 energy > focused 96 | 0.9038 vs 0.9028 | LIT (tiny) |
| B1 | record 1024 vs 1536 peak: < 5% at 0.725, < 15% at 0.80 | −0.58% (0.725), −0.43% (0.75), +0.31% (0.775), +1.46% (0.80) | LIT |
| B2 | 2048 vs 1536 at 0.805: < 1% | 797.01 vs 796.65 (+0.045%) | LIT |
| K1 | Lean NSD | NSD.nsd proved; first build left two unused simp arguments (warnings, gate allows 0); removed | LIT |
| K2 | gate 34 on the lab's real coefficients | 0 negative off-diagonals, 0 positive row sums, asymmetry 4.5e-14; known-bad (×1.01) asymmetry 9.9e-3 caught | LIT |

STOP-FLAG on the request as worded: "symmetric with non-positive row sums" is NOT enough for negative semi-definite. The
off-diagonal entries must also be ≥ 0. Counterexample: A = [[−1, −1], [−1, −1]]. Its row sums are −2 ≤ 0 and it is
symmetric, but for x = (1, −1), xᵀAx = −1 + 1 + 1 − 1 = 0, and for A = [[0, −1], [−1, 0]] (row sums −1) xᵀAx = +2 at
x = (1, −1). The extra condition is written into K1, and K2 checks that the solver meets it.

## The error bar on the record
Up to t = 0.80 the record's peak moves by at most 1.5% between its own 1024 and 1536 grids, and by 0.05% between 1536 and
2048 at t = 0.805. Its error bar is about ±1.5% until 0.80. The toy's late gap (focused 384: 27% short at t = 0.7, 44% at
0.82) is therefore the TOY's, not the record's. Past 0.805 the record has no finer check: its width meter showed the resolution
starting to run out (v0+23), so "56% at 0.82" carries an unknown record error on top.
## The gentle focus
At N = 192, t = 0.82: energy loss uniform 0.0637 · focused 0.0589 · gentle 0.0571. Peak uniform 128 · focused 285 · gentle 255.
The gentle grid buys the most energy and keeps 90% of the focused peak. It's a real but small gain (10% less loss than uniform).
The leak is mostly smearing everywhere; no static grid layout removes it.
Score: all 7 LIT (J1 J3 small). Caught by a control: 1 (the zero-warning gate on K1's first build).
