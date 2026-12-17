# 039 · "A2 was still pre-asymptotic at 32×; at 64× its order is ≥ 0.8" (v0+28 call A1)
WHAT IT WAS: The call that A2's slow order (0.71 from 8×→16×→32×) would rise past 0.8 one halving later.
KILLED BY: REFINE 64. The order from 16×→32×→64× is 0.7996, and the operand (|slope − (−4.12)|) went 0.2644 → 0.2686 → 0.2662: it turned back.
CAUSE: Both readings I offered ("slower than first order" or "not yet asymptotic") assume the value walks one way toward its limit. A2's doesn't. It is a fitted slope over a window, and a finer step can move the fit both ways.
REPLACED BY: turned() in margins.py, which flags a reversal; A2 is labelled slow with a turn, and its verdict (DEAD, 0.266 vs 0.3) held at every step from 8× to 64×.
WHY IT'S KEPT: An order is a statement about a monotone path. Check the path before reading the order.
