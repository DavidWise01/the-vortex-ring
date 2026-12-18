# 066 · the normwise nudge as the simulator fix: x + δ·‖x‖·s (v0+43, calls N1, N2)
WHAT IT WAS: Since the relative nudge x·(1 + δs) is blind to small elements, give every element the same absolute error, as rounding does.
KILLED BY: the 1–32× sweep. At 32× it is still 70× (full) and 80× (floor) short of S1's real drift, and grows as N^0.50.
CAUSE: It fixed the SIZE on the small components but not the ALIGNMENT. A fixed sign pattern added in the lab frame meets a state that rotates step to step, so it random-walks. The real errors on the leak components keep 11% of their alignment.
REPLACED BY: no simulator yet. S1 gets its bound from the measured error itself (closure: 0.53 of the bound at 1×).
WHY IT'S KEPT: It closed a factor of 3, and the factor it left open, about 70 ≈ 0.11·√N at these step counts, is the alignment it lacked.
