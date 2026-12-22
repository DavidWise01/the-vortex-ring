import Dot
/-! KnownBad67 (v0+66): "the claim holds at zero tolerance". Two concrete claims: at A = R = 0 the original and `and → or` agree.
Both are false; decide must reject both. -/
-- claim 1: D = 1
theorem holds_at_zero : Corner.original 0 0 1 = Corner.mutantOr 0 0 1 := by decide
-- claim 2: D = 7
theorem holds_at_zero_seven : Corner.original 0 0 7 = Corner.mutantOr 0 0 7 := by decide
