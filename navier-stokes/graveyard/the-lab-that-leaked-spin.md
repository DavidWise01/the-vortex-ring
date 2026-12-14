# the-lab-that-leaked-spin  (v0+24 -> v0+25, 2026-12-14)
WHAT IT WAS   lab.html's first live solver: Γ and η stored at grid points and carried by tracing each point back along
              the flow and blending its four (then sixteen, clamped) neighbours.
KILLED BY     Call C2 (v0+24): the total Σ rΓ rose +20% by t = 2.15 at N = 96.
CAUSE         Re-sampling a field is not bookkeeping. Nothing forces what one point gains to be what another loses,
              so the blend can create or destroy spin. Cubic blending with clamping cut the energy drift, not this.
REPLACED BY   Flux form (v0+25): rΓ in cells, fluxes on faces from corner ψ, each face's amount taken from one cell
              and given to the next. Drift ~1e-15. Lean Conserve proves the bookkeeping; gate 29 measures the floats.
              A minmod limiter was tried first and lost more energy (0.96 vs 0.985 at t = 0.46); MC kept.
WHY IT'S KEPT It looked right: smooth, stable, energy within 4%. The spin total was the only gauge that saw it, and
              it was only on the page because the v0+24 build put every conserved quantity on the dashboard.
