# 016 · "The exchange-time gradient turn is an extra x-turn" (v0+9, F1, F2, F2b)
WHAT IT WAS: My model of the 0.0056 shortfall: the gradient keeps turning about x during each exchange pulse, so trimming the x-turns by the same angle removes it. Predicted fold f ≈ 5 (between 2 and 12).
KILLED BY: F1/F2 (the 0..14 scan was still rising at its edge) and F2b (peak f = 28.75: 0.86 rad of trim for a 0.15 rad shortfall).
CAUSE: While J is on, the state precesses about z, so the gradient's x-push spends most of its time pointing in other directions. The residual is mostly a tilt, not an over-rotation. A trim along x reaches it only at a slant, so it takes ~6× more trim.
REPLACED BY: the measured fold (f = 28.75, P0 0.9993), or the averaged tune (P0 0.9995).
WHY IT'S KEPT: The fix worked and my reason for it was wrong. A scan with a fixed edge caught that; a single optimizer would have hidden it.
