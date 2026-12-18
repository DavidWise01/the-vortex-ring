# 058 · "the simulated-rounding k calibrates at ≤ 100 on the law class" (v0+40 call S2)
WHAT IT WAS: The prediction that a per-step random ±ε·(1 + ‖A‖) nudge reproduces real round-off within a factor of 100 on every law-class case.
KILLED BY: v0+5 S1 at 32×: measured long-double drift 1.53e-8, simulated 2.62e-11, ratio 585. The other five reachable cases sit between 0.002 and 6.
CAUSE: Random signs. The simulator's per-step errors cancel and add like √N; S1's real rounding leans one way and adds like N, which v0+32 showed and proved (its known-bad rejected "the total stays within √N·ε"). 585² ≈ 3.4e5, the order of S1's step count at 32×. The simulator was built in v0+39 without consulting v0+32's finding.
REPLACED BY: k_sim = 1000 recorded honestly (it still covers all 33 outside-law verdicts, as does k = 100), and a same-sign simulator mode named as the next fix.
WHY IT'S KEPT: The project's own record held the reason, three versions earlier. Reading the graveyard before building would have caught it.
