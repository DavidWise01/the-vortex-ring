# Calls for v0+5 (2026-12-10), written before any code
## 1. Carry the swirl: a given flow (from a stream function ψ, zero on the can's walls) carries Γ, flux form
- S1 face fluxes taken as differences of ψ at cell corners make every cell's net inflow exactly 0
  (nothing piles up), for ANY ψ. ~90%
- S2 flux form keeps the total swirl Σ V·Γ exactly, for ANY face values (upwind or not), when the wall
  fluxes are 0. Provable by double telescoping. ~85%
- S3 upwind face values + a step small enough (inflow·dt ≤ cell volume) never make a new peak or dent. ~80%
- S4 KNOWN-BAD: the non-flux form (u·∇Γ at cell centres) drifts the total. ~75%
- S5 adding friction with the walls held at 0: the total only goes down (swirl drains through the walls). ~80%
## 2. The 2D carrying term on the wrapped box (vorticity ω, stream function ψ)
- B1 there is a way of writing J(ψ, ω) that keeps BOTH energy (Σψω) and enstrophy (Σω²) exactly,
  checkable in exact integers; each single simple form breaks at least one. ~75%
- B2 2D vorticity is only carried, never stretched: with that form and no friction, Σω² holds to the
  time-stepping error; two same-sign vortices orbit and merge. ~70%
## 3. Shocks
- K1 a shock-capturing flux (upwind-biased, flux form) has no wiggles past t = 1: no new peaks or dents,
  total variation never rises, energy falls at the shock as the real equation says. ~85%
- K2 KNOWN-BAD: a non-flux upwind form freezes a 1→0 step; the flux form moves it at speed 1/2, the
  speed the jump in flux over the jump in u gives ((1/2 − 0)/(1 − 0)). ~85%

## SCORED after the runs (appended; calls above untouched)
- S1 HIT: integer ψ, every cell's net inflow 0; proved for every ψ (SwirlCarry.nothing_piles_up)
- S2 HIT: proved for ANY face values with zero wall flux (SwirlCarry.flux_form_keeps_the_total, double telescoping
  + a sum-swap lemma); measured drift 0 over 400 upwind steps while the field moved by up to 0.52
- S3 HIT (measured): range stayed in the start range at the safe step; 1.5× the step made a dent (−0.052)
- S4 HIT, second try: the first known-bad "drifted" by blowing up (1.6e4) — that measured instability, not the
  leak. Rewritten: small step, still bounded (max|Γ| 1.0023), total leaks 1.0e-4
- S5 HIT: total only fell; 3.6% left after 400 steps — drained through the walls
- B1 HIT (exact integers, 300 boxes 3×3..12×12; NOT proved in Lean): plain breaks both; flux-1 keeps
  enstrophy only; flux-2 keeps energy only; their average keeps both
- B2 PARTIAL. Conservation HIT (drift 1.7e-12 / 8.0e-12 to t = 10). "Never stretched" holds while resolved
  (peak within 2% to t = 10) but later the grid overshoots: peak ×1.135 at t = 20 on 64², ×1.046 on 128² —
  grid noise, shrinking with resolution. "Orbit and merge": NOT observed — still 2 peaks at t = 10, and by
  t = 30 the 64² grid shows 8 (noise). MISS on merging.
- K1 HIT: no new peaks/dents, total variation never rose, total u drift 5e-17; energy at t = 2: exact 0.6617,
  256 points 0.6485, 512 points 0.6563 (gap 0.013 → 0.005). Price: 1.5% lost by t = 1 where the exact loses 0
- K2 HIT: flux form moves the step to 9.98 (exact 10.00); non-flux stays at 7.98 (frozen)
