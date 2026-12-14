# Calls v0+29 (2026-12-14) — does the toy converge, and how far is it from the real run?
Written BEFORE any run. Scheme: limited flux (MC) + SSP-RK3, corner-η layout, ν = 0, "can" preset (same start as the gated runs:
Γ = 8r²·exp(−((r−0.45)² + (z−0.5)²)/(2·0.12²))). Known: uniform N = 96 energy at 0.82 = 0.8955; focused N = 96 = 0.9036.

| id | call | scored | stamp |
|----|------|--------|-------|
| G1 | E48 < E96 < E192 at t = 0.82, both grids | uniform 0.848 < 0.896 < 0.936; focused 0.861 < 0.903 < 0.941 | LIT |
| G2 | loss shrinks ≥ 1.5× from 96 to 192 | uniform loss 0.152 → 0.104 → 0.064 (÷1.46, ÷1.64); focused 0.139 → 0.097 → 0.059 (÷1.43, ÷1.65). Order 0.54 → 0.71 (×2 grid), rising, not yet asymptotic | LIT |
| G3 | peak at 0.82 changes > 20% from 96 to 192 | uniform 56 → 128 (+127%); focused 162 → 285 (+76%) | LIT |
| G4 | focused beats uniform on energy at every N | 0.861 > 0.848, 0.903 > 0.896, 0.941 > 0.936 | LIT |
| V1 | t = 0.3 peak within 10% of the record | 63.25 vs 63.16 (+0.14%) | LIT |
| V2 | t = 0.5 within 25%; t = 0.7 below by > 25% | t = 0.5: 136 vs 234 (−42%) — first half DEAD; t = 0.7: 169 vs 567 (−70%) — second half LIT | DEAD (half) |
| V3 | peak location within 0.03 at 0.3 and 0.5 | t = 0.3: (0.632, 0.636) vs (0.636, 0.635) ✓. t = 0.5: (0.665, 0.673) vs (0.667, 0.326), the MIRROR ring. The two rings are mirror images (z ↔ 1 − z, opposite sign) and equal to the precision that decides which one wins. |z − ½| agrees within 0.001 | DEAD as worded (z); LIT under the mirror |

## Found on the way (before the scored runs)
- The first N = 192 focused run read energy 1.0045 at t = 0.3, a RISE. Cause: ψ under-solved. The stages used 60 sweeps at a
  fixed over-relaxation of 1.85, which is far from optimal at N = 192. Fixes: ω = 2/(1 + 3/N) and sweeps scaled with N
  (60·N/96). After the fix: 0.99974, no rise. The same bias inflated the earlier focused N = 96 numbers a little:
  E(0.3) moved from 0.99916 to 0.99840 once ψ was properly solved. Gate 33 now plants an under-solved ψ and must see a rise.
- A three-grid Richardson extrapolation with a FREE order fails here: it fits order 0.22 and extrapolates the energy to 1.18
  (uniform) and 1.33 (focused), which is impossible for ν = 0, where the exact answer is 1. The grids are not yet in the
  asymptotic range. Using the known exact value 1 instead: the loss falls ÷1.46 then ÷1.64, an order rising from 0.54 toward 1.
- Peak at t = 0.5 vs the record (234): errors 149, 98, 47 at N = 48, 96, 192. That is roughly halving, so the toy's peak
  converges toward the record, at about first order. At t = 0.7 (record 567) the errors are 482, 399, 282: still far
  from that rate.
Score: G1 G2 G3 G4 V1 LIT · V2 half DEAD · V3 DEAD as worded (LIT under the mirror). Caught by a person: 1 (the ψ bias at N = 192).
