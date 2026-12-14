# Calls v0+24 (2026-12-14) — the lab page
Written AFTER one smoke run of the page (the first screenshot), BEFORE the scored runs below. Stated plainly so nobody
reads these as blind calls.

| id | call | scored | stamp |
|----|------|--------|-------|
| C1 | live solver holds energy within 5% over t ≤ 2 at N = 96, no viscosity | E/E0 between 0.964 and 1.014 through t = 2.15 | LIT |
| C2 | live solver holds total swirl ΣΓ·r within 5% over the same run | 0.980 → 1.200 by t = 2.15: drifts +20% | DEAD |
| C3 | live solver's sheet gets thinner than 4 cells before t = 1 | 1.9 cells at t = 0.66; the badge flags "grid, not flow" | LIT |
| C4 | recorded mode at t = 0.805 shows the logged depth 796.6–796.8 | 796.6 | LIT |
| C5 | no page errors in either mode (headless, software GL) | 0 errors | LIT |
| C6 | gate 28 catches a quietly rescaled frame | caught | LIT |

C2 DEAD, cause: semi-Lagrangian carrying is not conservative; each back-trace and interpolation leaks or adds Γ.
Cubic interpolation with clamping (shipped) cut the energy drift but not the swirl drift. The page now shows ΣΓ/ΣΓ₀
live so the drift is visible, not hidden. The fix (flux-form carrying, as in the gated solver) is recommendation 1.
