# Calls v0+27 (2026-12-14) — less smearing, and the early energy rise
Written BEFORE the runs. Baselines (v0+26, N = 96, ν = 0, t = 0.82): uniform MC 0.9104, focused MC 0.9134,
uniform N = 192 MC 0.9476. Focused energy rose ~0.25% before t = 0.3.

| id | call | scored | stamp |
|----|------|--------|-------|
| S1 | Koren on the uniform N = 96 grid keeps ≥ 0.925 at t = 0.82 | 0.9085, the same as MC (0.9085) to 4 places | DEAD |
| S2 | Koren keeps every face value between its two cells | 0 outside, every audit | LIT |
| S3 | Koren costs ≤ 1.5× MC per step | 1.0× (5.0 s vs 5.0 s) | LIT |
| R1 | the early rise is at least half READOUT | matched readout rises MORE (5.0e-3 vs 3.7e-3 focused; 2.6e-3 both on uniform) — the rise is real | DEAD |
| R2 | corner-η push converges to ∂z(Γ²)/r⁴ | uniform 1.26e-2 → 3.23e-3 → 8.09e-4 (×3.90, ×4.00); focused 8.5e-2 → 2.2e-2 → 5.7e-3: second order | LIT |
| R3 | corner-η layout: the energy never rises (≤ 1 + 1e-4) | still rises: 5.3e-3 focused, 3.2e-3 uniform | DEAD |
| R4 | corner-η no worse at t = 0.82 (MC) | focused 0.9122 vs 0.9134, uniform 0.9085 vs 0.9104: 0.001–0.002 worse | DEAD (narrowly) |
| R5 | Σ rΓ drift < 1e-12; the hole known-bad still caught | ~1e-15; caught at 3.9e-5, but only after a fix: the first run returned NaN (the wall-face rebuild read a cell outside the grid) and the gate printed MISSED | LIT after fix (control caught it) |

Note on R2, written before running anything: working the pairing out on paper showed the "textbook fix" cannot be a local
formula in the v0+26 layout. There ψ lives on corners and η in cells, and the stream-function solve averages four cells
into each corner. Exact pairing would require the average of four cell sources to equal a given corner value at every
corner, which is a global system and not a stencil. The fix is to move η to the CORNERS (dual cells centred on the
corners, carrying fluxes built from the cell-centre ψ). Then the push term at each corner is minus the regrouped
swirl-face exchange divided by 2 × the corner's area: local and exact by construction. The original R2 ("exact to 1e-12") would then be true
by bookkeeping alone, so it is no test; R2 now tests that the construction is the RIGHT physics (it converges to the
push term), and R3 tests what the user actually cares about (no rise).

## Where the early rise comes from (diagnosis, N = 96 uniform, max rise for t ≤ 0.3)
| run | rise |
|---|---|
| can, MC, CFL 0.35, 120 ψ sweeps | 3.2e-3 |
| same, 600 ψ sweeps | 3.2e-3 (not the stream-function solve) |
| same, CFL 0.12 | 1.7e-3 (the time step is part of it) |
| SMOKE (no swirl at all, so no push term), MC | 1.8e-3 |
| smoke, centred faces, CFL 0.12 / 0.04 | 1.3e-3 / 5.3e-4 |
| smoke or can, first-order upwind | none, but energy 0.928 by t = 0.3 |
So the rise comes from how the ROLLING is carried, not from the push: a ring with no swirl also rises. The flux-form carrying of η
conserves the circulation, but it does not respect the energy pairing ⟨ψ, rη⟩. Compressive limiters sharpen η and can add
energy, and the two-stage time step adds its own share. Last turn's recommendation 2 named the wrong term.
Score: S2 S3 R2 R5 LIT · S1 R1 R3 R4 DEAD. Caught by a control: 1 (gate 29's hole known-bad, NaN).
