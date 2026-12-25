import Dot
/-! KnownBad87 (v0+86): the product bound misread. Both are false; decide must reject both. -/
-- claim 1: the bound as an equality (9 at B·C = 4 has ceiling 3; ceil 3 2 is 2, and 2·2 = 4)
theorem mul_is_equal : Ceil.ceil (3 * 3) (2 * 2) = Ceil.ceil 3 2 * Ceil.ceil 3 2 := by decide
-- claim 2: the bound reversed (4 ≤ 3)
theorem mul_reversed : Ceil.ceil 3 2 * Ceil.ceil 3 2 ≤ Ceil.ceil (3 * 3) (2 * 2) := by decide
