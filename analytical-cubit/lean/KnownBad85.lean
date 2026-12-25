import Dot
/-! KnownBad85 (v0+84): the ceiling of a sum misread. Both are false; decide must reject both. -/
-- claim 1: the ceiling adding exactly (1 + 1 at B = 2: the parts give 2, the whole gives 1)
theorem adds_exactly : Ceil.ceil 1 2 + Ceil.ceil 1 2 = Ceil.ceil 2 2 := by decide
-- claim 2: the lower bound without its +1 (2 ≤ 1)
theorem lower_without_one : Ceil.ceil 1 2 + Ceil.ceil 1 2 ≤ Ceil.ceil 2 2 := by decide
