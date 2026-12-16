# 015 · "BB1 pays ≥ 1.5× the plain swap's tilt loss" (v0+8, B6)
WHAT IT WAS: My call: BB1 runs three exchange pulses where the plain swap runs one, so tilt noise should hurt it more.
KILLED BY: B6: plain 0.0400, BB1 0.0026 (0.07×).
CAUSE: Wrong premise. In BB1 the swap itself is the gradient's Rx(π) and needs no exchange, so it is tilt-proof (B6b: 4.7e-12). The plain swap puts a long exchange pulse INSIDE the swap. BB1's three pulses only steer short correction turns.
REPLACED BY: B6b, which names the honest price: about 0.003 of tilt loss for 0.046 of nuclear robustness.
WHY IT'S KEPT: I counted pulses instead of asking what each pulse is for.
