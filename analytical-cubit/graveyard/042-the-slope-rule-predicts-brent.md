# 042 · "The slope rule e′(f*)/(2c) predicts Brent's measured moves of P4's peak within 3×" (v0+30 call F3)
WHAT IT WAS: The call that a smooth step error e(f) explains how far v0+11 P4's peak position moves between step sizes.
KILLED BY: the P4 probe. The slope rule predicts the PARABOLA-FIT moves almost exactly (3.78e-6 vs 3.78e-6, 4.49e-8 vs 4.52e-8, 1.10e-8 vs 1.12e-8, 3.00e-9 vs 3.05e-9). Brent's moves are 1.0e-5, 1.9e-5, 7.0e-6: 200× to 2000× more.
CAUSE: P4's peak has curvature c = 6.3e-6. A move of 1e-5 in f changes P by 6e-16, about one floating-point unit. Brent compares P values, so it can't place the peak more finely than √(ε/c) ≈ 6e-6. What it reports inside that band is set by rounding in P, not by the step. The √ rule from last turn was right in form, with ε = machine epsilon, not the step's height error.
REPLACED BY: the peak position from a parabola fitted across a stated window (25.4154 ± 0.05): order 2.02 and 1.87, settled.
WHY IT'S KEPT: A search that compares values can't find a maximum flatter than the values' last digit. Fit the shape; don't hunt the top.
