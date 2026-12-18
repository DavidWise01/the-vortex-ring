# 057 · "a jump is crossed at the first c where a 10× bigger nudge gives a ≥ 20× bigger move, reaching half the largest move" (v0+40 calls, flag 2)
WHAT IT WAS: The rule written into v0+40's calls file, before any run, for "how big a nudge it takes to cross the jump".
KILLED BY: the ladder itself. v0+18 E1 moves 5.2e-3 at c = 1, 13% of its plateau (~4e-2), and grows slowly after; v0+21 C5 sits at its plateau from c = 1. Neither ever shows a ≥ 20× step, so the rule called both "never crossed": the two verdicts most in the jumpy regime at rounding size were the ones it rated safest.
CAUSE: The rule read the SHAPE of the operand's response, and early saturation looks like no jump at all. Nothing in it asked whether the verdict moved.
REPLACED BY: the verdict-level rule. c_flip = the first c at which any operand's pass/fail result changes; safe if c_flip ≥ 10. Stake toward the bar is recorded at every c. The shape rule stays in the record as a description.
WHY IT'S KEPT: It was written down before the data, which is the only reason it could be caught. A rule invented after looking would have fit.
