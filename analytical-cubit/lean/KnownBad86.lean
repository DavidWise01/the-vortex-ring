import Dot
/-! KnownBad86 (v0+85): scaling misread. Both are false; decide must reject both. -/
-- claim 1: scaling only L (4 at B = 2 has ceiling 2; 2 at B = 2 has ceiling 1)
theorem scales_only_L : Ceil.ceil (2 * 2) 2 = Ceil.ceil 2 2 := by decide
-- claim 2: the upper bound as an equality (2 at B = 2 has ceiling 1; twice the ceiling of 1 is 2)
theorem upper_is_equal : Ceil.ceil (2 * 1) 2 = 2 * Ceil.ceil 1 2 := by decide
