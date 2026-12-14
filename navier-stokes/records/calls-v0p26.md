# Calls v0+26 (2026-12-14) — the live solver on a focused grid
Written BEFORE any run of the focused live solver. Same cell count (96 × 96) both ways; the focus is the checked
solver's "gentle" setting (r: bumps at 0.70 w 0.15 and 0.71 w 0.035, A 6; z: 1/3, 2/3 w 0.10 and 0.33, 0.67 w 0.03, A 5).

| id | call | scored | stamp |
|----|------|--------|-------|
| F1 | energy at t = 0.46: focused ≥ 0.99 (uniform was 0.985) | 0.9936 (first read 1.0048 with 30 ψ sweeps: unconverged ψ, energy read HIGH; 120 sweeps 0.9936, 300 sweeps 0.9922) | LIT |
| F2 | energy at t = 2.15: focused ≥ 0.90 (uniform was 0.85) | 0.697 — WORSE than uniform (0.844) | DEAD |
| F3 | Σ rΓ drift on the focused grid stays < 1e-12 (the bookkeeping does not care about spacing) | ~2e-15 | LIT |
| F4 | the "fewer than 4 cells" warning starts later on the focused grid than on the uniform (uniform: before t = 0.505) | 0.566 vs 0.535 (same crude meter both ways) | LIT, barely |
| F5 | focused costs ≤ 5× the wall time per unit of simulated time (smaller cells force smaller steps) | 3.0× (35.4 s vs 11.6 s to t = 2.2) | LIT |
| F6 | the axis spike seen at N = 48 uniform near t = 3.2 also appears at N = 48 focused | uniform 591 @ 3.16, focused 123 @ 3.26: no spike | DEAD — the spike belongs to the coarse uniform grid |

## Second round of calls (written after round 1 was scored, before these runs)
Writing the next Lean step showed a problem in the limiter. On a stretched grid, the MC cap ("at most twice the slope
to the neighbour") is measured per unit length between CENTRES. But the face value sits HALF A CELL away. When a cell
is wider than its neighbour, the face value can go past the neighbour's value, which creates a new extreme.
Fix: cap the offset to the face directly, so slope·dr/2 ≤ the step to the neighbour on each side (on a uniform grid
this is the old cap, unchanged).

| id | call | scored | stamp |
|----|------|--------|-------|
| L1 | face audit on the focused grid, OLD cap, t ≤ 0.5: some face values fall outside their two neighbours (> 0) | 1257 faces | LIT |
| L2 | same audit, NEW cap: zero faces outside, at every audit | 0 | LIT |
| L3 | the fix moves the focused energy at t = 0.82 by less than 0.002 | 0.91315 -> 0.91336 (0.0002) | LIT |
| L4 | on the uniform grid the new cap changes nothing: identical Q to the last bit | same totals, but single cells differ in the 17th digit (2·Δ/dr is not exactly 2 in floating point) | DEAD (to the last bit); LIT to 1e-15 |

## What the round-1 numbers say (diagnosis runs, not calls)
- energy at t = 0.82, N = 96: uniform 0.9104, focused 0.9132. The focus barely moves it.
- uniform N = 192: 0.9476 (loss 0.052 vs 0.090 at N = 96): the loss shrinks when EVERY cell shrinks.
- uniform N = 96, half the time step: 0.9054. Not the time step.
- So the energy loss is spatial smearing spread over the whole can, not at the sheet. The premise of last turn's
  recommendation 1 ("bunching near the sheet stops the energy loss") is DEAD. What the focus does buy: a deeper peak
  (174 vs 78 by t ≈ 0.75, at N = 96), at 3x the cost.
- focused energy rises ~0.25% before t = 0.3 even with 400 ψ sweeps: the scheme on a stretched grid is not exactly
  energy-consistent. AMBER, shown live on the page.
Caught by a control: the axiom gate (3b) refused the first LimiterCap proof (omega on a conjunction pulled in
Classical.choice); split into two omega calls.
