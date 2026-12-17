# 053 · "v0+18's E1/E5 moved because a window anchor crossed a rounding boundary" (v0+37 working hypothesis, never stamped)
WHAT IT WAS: The first explanation for long double moving v0+18 E1 by 7.45e-4: v0+30 had shown that round(vertex, 3) and window starts are discontinuous, so a 1e-16 nudge could tip them.
KILLED BY: the nudge test. A throwaway copy of v0+18 shifted the vertex by ±1e-14 in plain double: E1 moved 0, E5 moved ~1e-9, E4 and E7 moved 0.
CAUSE: The known mechanism was reached for before measuring. The real cause, found next, was P(f) itself: 1.3e-9 apart between the two expms, from norm-scaled error (052).
REPLACED BY: the in-process probe (P(f) under each expm, then one matrix refereed by 40-digit mpmath).
WHY IT'S KEPT: It was cheap to kill (36 s) and it was killed before it reached the record. That's the order it should go in.
