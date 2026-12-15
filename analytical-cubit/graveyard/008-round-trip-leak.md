# 008 · the round-trip leak metric (and the v0+3 "leak × 0.1")  (died 2026-12-15, v0+4)
WHAT IT WAS   leak = upper charge-state population after ramp up and straight back down.
KILLED BY     F4: measured on a single pass, the soft landing leaks MORE than the arctan ramp (2.0e-4 vs 1.0e-4).
CAUSE         a round trip lets the amplitude leaked on the way up interfere with that leaked on the way down; the
              result swings with timing (v0+3's C scan already showed it: 3.2e-4 at T = 3, 5.6e-7 at T = 4).
REPLACED BY   single-pass leak in the instantaneous eigenbasis at arrival.
WHY IT'S KEPT it produced a LIT that had to be retracted. A metric that depends on a phase you didn't choose is not a metric.
