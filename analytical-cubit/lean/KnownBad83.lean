import Dot
/-! KnownBad83 (v0+82): the division-free ceiling misread. Both are false; decide must reject both. -/
-- claim 1: the floor in place of the ceiling (L = 3, B = 2: ceiling 2, floor 1)
theorem floor_for_ceiling : Ceil.ceil 3 2 = 3 / 2 := by decide
-- claim 2: the search with too little fuel (L = 7, B = 1 needs 7 steps; with 3 it stops at 3)
theorem short_fuel : Ceil.search 7 1 3 0 = 7 := by decide
