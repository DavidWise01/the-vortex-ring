# 045 · "Every verdict whose round-off gap grows with N is a leak or a small P difference (operand < 1e-3)" (v0+32 call D3)
WHAT IT WAS: The call that one-way round-off only shows where the signal is tiny, as it did in v0+5 S1.
KILLED BY: v0+7 P1. Its gap grows ×2.04 per doubling (1.07e-12 → 2.18e-12), on a swap probability of 0.99967.
CAUSE: One-way round-off grows ∝ N for ANY quantity built from many steps; the gap doesn't care how big the operand is. What the signal size changes is whether the gap MATTERS: for v0+7 P1 the gap is 1/740 of the step's own move (1.6e-9) and 1/9000 of the verdict's slack, so it is harmless. For v0+5 S1 it was 40× the step move.
REPLACED BY: the ratio gap ÷ step move as the test of whether round-off matters (≥ 1 matters, ≪ 1 doesn't), recorded beside the flag.
WHY IT'S KEPT: A drift can be everywhere and still matter almost nowhere. Measure it against the error it competes with.
