# What this run shows, t = 0 to 0.70 (written 2026-12-11, v0+18; frozen)

Scope. One flow: swirling water in a closed can (axisymmetric, walls on every side), started from one smooth blob,
solved with one scheme that keeps the swirl total exactly and the energy to time-step error. Nothing below speaks
about any other start, any other container, viscous water, or any time after t = 0.70.

What forms. A thin sheet of concentrated eta (the swirl's turning rate around the ring, over r) appears near
t ≈ 0.375 at about r = 0.70, z = 0.31 (and its mirror at z = 0.69). Across it, eta is a single narrow trough, not
two layers (v0+15). Its length along the can shrinks more slowly than its width: it flattens (v0+16).

What is settled, with error bars from grid refinement (sloped remap hand-offs, total kept to 12 digits):
- width at half depth:  t ≤ 0.45 within ~1% (384/512/768); 0.475-0.60 within 0.2-2% of 1536
                        (limit 0.00429 at 0.60, two grid triples agree to 0.3%).        records/depth_v0p17/
- depth (peak |eta|):   0.55-0.60 within 0.8-2.4% of 1536 (≈ 399 at 0.60).              records/depth_v0p17/
- 0.60-0.70:            two grids (768, 1024) agree within 5% on width and depth;
                        no third grid; not extrapolated.                               records/verdict_v0p18/
- time step:            halving it changes nothing (1.8e-9).                           records/wide_v0p14/

How it changes. Width shrinks roughly exponentially. Its rate fell from ~5.5 (t 0.375-0.50) to a low near t = 0.6,
and from 0.6 to 0.70 has held at roughly 2.5-3.5 on both grids. Depth grows, its rate falling from ~8 to ~3.4.

Finite-time collapse. Three fixed rules, set before any fit (v0+11): a power law must beat the exponential by 2x in
squared error, its end time must move < 0.02 when any one point is dropped, and two grids must agree on it within
0.02. On every grid and every measure tried (wall thickness, width, best series to 0.70): no end time passes.
The power law always runs to the edge of its scan.

What this is and isn't. It is evidence that, in this can, from this start, up to t = 0.70, the sheet thins at a
steady exponential rate and shows no sign of a finite-time collapse. It is not a proof of anything about the
equations, it says nothing past 0.70, and exponential thinning at a steady rate still makes the sheet unresolvable on
any fixed grid eventually (at 2.7 per unit time, a 1024 grid runs out of cells — width < 3 cells — near t ≈ 1.25).

Open. Why the thinning stopped slowing near t = 0.6; what the opposite-sign layer that appears at t ≈ 0.43 (14% of
depth by 0.60) does; why the squeeze across the sheet rises after 0.6 while thinning holds steady; the turning of the
sheet's normal (~45° over 0.475-0.70).
