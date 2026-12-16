# 014 · Calibrate BB1's holds at δ = 0 (v0+8, B4 and B4b)
WHAT IT WAS: Tune BB1's three exchange holds so the swap is perfect when the nuclear field is zero, then freeze them.
KILLED BY: B4 (unbounded: P 0.99996, but nuclear loss 0.134, 2.8× WORSE than no correction) and B4b (bounded ±0.15 rad: every shift ran to the bound, recovery fell from 96.4% to 86.8%).
CAUSE: A one-point objective cannot see robustness. The optimizer found other sequences that hit δ = 0 exactly and do not cancel the first-order term. Bounded, it still traded robustness for fidelity at that one point.
REPLACED BY: the naive holds (96.4% recovery). Next: calibrate on the δ-averaged loss.
WHY IT'S KEPT: A calibration that looks better on the bench made the device worse on average. The scorer caught it only because it averaged over δ.
