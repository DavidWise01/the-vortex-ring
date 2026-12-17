# 043 · "In long double, v0+5 S1's 16×→32× move is ≥ 100× smaller than in double" (v0+31 call X2)
WHAT IT WAS: The call that once round-off is removed, the 16×→32× move (7.4e-9 in double) would drop by two orders of magnitude.
KILLED BY: the long-double run. Its moves are 1.49e-9 (8×→16×) and 3.62e-10 (16×→32×): 20× smaller than double's, not 100×.
CAUSE: I assumed the whole move was round-off. Part of it is real step error, and in long double that part shows: the moves shrink ×4.1 per halving, order 2.04. Nothing can shrink below the step's own error. The round-off is the gap between double and long double, which doubles at each halving (3.7e-9, 7.6e-9, 1.5e-8): round-off growing in proportion to the number of steps.
REPLACED BY: the split, recorded: step error order 2 (long double), plus a round-off gap ∝ N (double).
WHY IT'S KEPT: Removing one error source reveals the next. A "how much smaller" call has to subtract what's left, not assume zero.
