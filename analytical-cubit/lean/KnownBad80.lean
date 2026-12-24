import Dot
/-! KnownBad80 (v0+79): the contrapositive misread. Both are false; decide must reject both. -/
-- claim 1: missed at ε′ ⇒ missed at a smaller ε (missed at ε = 1, caught at ε = 1/5, rel = 1/2, K = 5/4)
theorem missed_smaller_eps : (Near.rule 1 1 5 4 1 2 = false → Near.rule 1 5 5 4 1 2 = false) := by decide
-- claim 2: missed at K ⇒ missed at a larger K (missed at K = 4/5, caught at K = 5/4, R = D = 3, ε = 1/5)
theorem missed_larger_k : (Near.rule 1 5 4 5 3 3 = false → Near.rule 1 5 5 4 3 3 = false) := by decide
