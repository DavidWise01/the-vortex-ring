import Dot
/-! KnownBad63 (v0+62): "and and or agree whenever one part is false". Two concrete claims, one per side. Both are false; decide must
reject both. -/
-- claim 1: the second part false
theorem agree_second_false : (true && false) = (true || false) := by decide
-- claim 2: the first part false
theorem agree_first_false : (false && true) = (false || true) := by decide
