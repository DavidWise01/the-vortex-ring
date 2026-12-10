# Calls for the toroidal swirl Lean (2026-12-10), written before any code
Reading of {{ x0 : y0 : z(1-inf) }}^2 : the axis x=0,y=0 for heights z = 1,2,3,... forever; "toroidal" = the swirl around it;
^2 = Gamma^2, Gamma = r * u_theta (circulation per 2*pi). Discrete, integer, core Lean only (no Mathlib). Replaces the three
always-True Navier-Stokes obligations of v084 with refutable ones; does NOT claim anything about smooth solutions.
## Planned theorems (each must compile; each universal one must hold for every height z >= 1)
- T1 on the axis Gamma = 0 and Gamma^2 = 0 at every height
- T2 centrifugal identity, cross-multiplied: (r*u)^2 * r = u^2 * r^3  (so u^2/r = Gamma^2/r^3 where r != 0)
- T3 any flow built from a stream function is divergence-free in every cell at every height (r-weighted fluxes)
- T4 the divergence condition is refutable (a flow that fails it) AND satisfiable (one that passes): not vacuous
- T5 swirl does not enter continuity: changing u_theta never changes divergence-freeness
- T6 the swirl push S = Gamma^2(z+1) - Gamma^2(z) is zero on the axis at every height
- T7 S is zero at every height if the spin does not change with height
- T8 S is blind to the direction of spin: S(-u) = S(u)   (the ^2 at work)
- T9 a ring of n equal samples around the axis carries n * Gamma (by induction)
## Calls
- (L1) all 9 compile under Lean 4.34 with no sorry and no axioms beyond propext, ~70%
- (L2) at least one needs a second attempt (tactic choice), ~80%
- (L3) the known-bad S(-u) = -S(u) is rejected by the compiler, ~97%
- (L4) T3 closes with omega alone, ~75%
