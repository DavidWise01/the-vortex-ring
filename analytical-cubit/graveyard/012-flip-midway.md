# 012 · "split the gradient swap and flip the sense midway"  (died 2026-12-15, v0+7; my own recommendation 1)
WHAT IT WAS   a spin echo applied to the gradient-driven half-swaps, to cancel nuclear wobble of the gradient.
KILLED BY     reading the algebra before running, then E1: the flipped sequence gives P(swap) = 3.7e-33.
CAUSE         the nuclear z-difference adds to the gradient on the SAME generator. An echo cancels errors that the
              flip turns around (a detuning); it cannot cancel an error lying along the very rotation it flips.
              Lean, KnownBad8: an error that commutes with the flip survives the echo.
REPLACED BY   BB1, a composite pulse that corrects rotation-rate errors using exchange to tilt the axis: 98.2% recovered.
WHY IT'S KEPT echo and composite pulses look alike on paper. Which one applies depends on whether the error commutes with the fix.
