import Dot
/-! KnownBad81 (v0+80): the threshold misread. Both are false; decide must reject both. -/
-- claim 1: the threshold form without q·D ≤ k·R (R = 1 < D = 2: the floored k·R − q·D reads 0 and the form says caught)
theorem threshold_no_condition : Near.rule 1 1 1 1 1 2 = decide (1 * ((1 - 1) * 2) ≤ 1 * (1 * 1 - 1 * 2)) := by decide
-- claim 2: the threshold with e and f swapped (R = 4, D = 3, K = 4/5, ε = 3: caught with equality, the swapped form says missed)
theorem threshold_swapped : Near.rule 3 1 4 5 4 3 = decide (3 * ((5 - 4) * 3) ≤ 1 * (4 * 4 - 5 * 3)) := by decide
