# Calls v0+30 (2026-12-15) — the record inside the lab, a fourth grid, the symmetry of L
Written BEFORE any run. Uniform grid, limited flux + RK3, ν = 0, can preset. Energy loss at t = 0.82 was 0.1518 / 0.1043 / 0.0637 at
N = 48 / 96 / 192 (÷1.455, ÷1.638).

| id | call | scored | stamp |
|----|------|--------|-------|
| N1 | N = 384 energy at 0.82 in [0.955, 0.975] | 0.9676 (2064 s, one core) | LIT |
| N2 | loss ratio 192 → 384 > 1.638 | 1.966: order 0.976 — first order reached | LIT |
| N3 | free-order Richardson on the last three: order in [0.6, 1.2], E∞ within 0.02 of 1 | order 0.38, E∞ 1.073 | DEAD |
| N4 | uniform peak at 0.82, N = 384, > 200 | 226.5 | LIT |
| O1 | overlay at every recorded frame time, no errors | table + gold 3D ring + slice marker at 0.300 … 0.400 in a headless run; overlay switches off for other presets; 0 errors | LIT |
| O2 | ratio at t = 0.3 reads 1.00 ± 0.01 | first build 1.013 (64.0 vs 63.2): the toy was sampled up to 8 steps after the frame's time. Toy peak now interpolated to the frame time: 63.3, ratio 1.00 | DEAD, LIT after fix |
| L1 | Lean: r-part of L symmetric, every spacing | proved (Symmetric.symmetric_r); first proof try failed (simp couldn't normalise the product), ac_rfl closed it | LIT |

## Why the free Richardson failed again, and what to use instead
Energy loss at t = 0.82, uniform: 0.1518, 0.1043, 0.0637, 0.0324 at N = 48, 96, 192, 384. Orders by pair: 0.54, 0.71, 0.98.
The order is still CHANGING across the three grids a free fit uses, so a fit built from differences lags it (0.38) and
overshoots (E∞ = 1.07). Two things are known here: the exact answer (E = 1 for ν = 0), and now the order on the finest pair (≈ 1).
With p = 1 from N = 192 and 384: E∞ = 0.9676 + (0.9676 − 0.9363) = 0.9989, within 0.0011 of the exact 1. Use a known-order
extrapolation from the finest pair; don't fit the order from three grids until three successive orders agree.
Peak at t = 0.5 (record 234): errors 178, 156, 123, 71 (ratios 1.14, 1.27, 1.72), entering first order only at the finest pair.
At t = 0.7 (record 567): 521, 504, 439, 340 (1.03, 1.15, 1.29), not yet.
Score: N1 N2 N4 O1 L1 LIT · O2 LIT after fix · N3 DEAD. Caught by a person: O2's late sample.
