# 064 · the first gap logger: raw smallest eigenvalue gap per dot5 step (v0+42)
WHAT IT WAS: min over adjacent eigenvalues of H, divided by ‖H‖, recorded per step through the norm hook.
KILLED BY: its own first run: 0.000 for both v0+5 and v0+7, and every v0+7 step contains an exact degeneracy (408,102 of 408,102).
CAUSE: Exactly degenerate levels make the eigenvectors arbitrary, but the propagator is exact there (exp of a multiple of the identity). The quantity that matters is the smallest gap that is NOT numerically zero.
REPLACED BY: the smallest gap above 1e-12·‖H‖, plus a count of degenerate steps.
WHY IT'S KEPT: A minimum is only as good as what it's allowed to be the minimum of.
