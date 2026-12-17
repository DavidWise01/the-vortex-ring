# 047 · "At 1×, every verdict the drift bound flags is a zero check" (v0+34 call Z2)
WHAT IT WAS: The call that a conservative bound (k·ε·N·scale) would only catch verdicts that test something is exactly zero.
KILLED BY: the screen: 18 flagged at 1×, 15 zero checks and 3 not: v0 A5 and v0+4 F5 (value 1.0 against a bar of 1.0) and v0+5 T1 (the integer 6 against 6).
CAUSE: My zero-check test only recognised "value under a tiny bar". A value sitting EXACTLY on its bar has slack 0, so any positive bound flags it. These are one-checks and integers, the same kind of exact test from the other side.
REPLACED BY: per-verdict measurement where possible: in long double at 1× F5 and T1 are unchanged (F5's binding comparison is between input parameters; T1 is an integer). A5 stays open (v0 doesn't use the five-level stepper).
WHY IT'S KEPT: Slack 0 isn't "close to the bar"; for exact tests it's the design. A screen needs a class for "exact by construction".
