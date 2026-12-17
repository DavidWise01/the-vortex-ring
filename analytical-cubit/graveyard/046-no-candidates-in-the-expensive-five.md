# 046 · "Among the expensive five-level scorers' verdicts, 0 have a slack under 1e-6" (v0+33 call M3)
WHAT IT WAS: A screen meant to show, without running them in long double, that no expensive verdict sits close enough to its bar for round-off to flip it.
KILLED BY: the screen itself: 5 of 44 numeric verdicts have slack < 1e-6 (v0+6 H4 1e-12, H-instrument 1e-15; v0+2 N7 1e-12; v0+1 B1 1e-10, B7b 1e-9).
CAUSE: All five are ZERO checks: a value that should be 0 (a symmetry, an identity, a known-bad leak of 1.5e-28) against a tiny bar. Their slack is small because the bar is small, not because the value is near a boundary. A slack threshold in absolute units can't tell them apart from a real near miss.
REPLACED BY: a direct look at 1× in long double: the five values move by at most 9e-15 (v0+1 B7b 0 → 9.0e-15 against a bar of 1e-9), and no verdict line of v0+1, 2, 6 changes. Even growing ∝ N to 32×, that's ≤ 3e-13, under every bar. The decision stands, by measurement: long double isn't worth these scorers' cost.
WHY IT'S KEPT: Small slack means "close to the bar" only when the bar is far from zero. For a zero check, compare the drift with the bar itself.
