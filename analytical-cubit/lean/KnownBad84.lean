import Dot
/-! KnownBad84 (v0+83): the ceiling's order misread. Both are false; decide must reject both. -/
-- claim 1: the ceiling rising with B (B from 1 to 2 at L = 3: 3 then 2)
theorem rises_with_B : Ceil.ceil 3 1 ≤ Ceil.ceil 3 2 := by decide
-- claim 2: the ceiling adding (1 + 1 at B = 2: 1 + 1 = 2, but the ceiling of 2 is 1)
theorem adds : Ceil.ceil 1 2 + Ceil.ceil 1 2 = Ceil.ceil 2 2 := by decide
