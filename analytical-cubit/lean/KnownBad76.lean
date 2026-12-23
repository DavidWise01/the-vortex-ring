import Dot
/-! KnownBad76 (v0+75): the mirror of Mono misread. Both are false; decide must reject both. -/
-- claim 1: at rel = 1, ε changes the verdict (K = 3/4 is missed at ε = 1 and at ε = 0 alike)
theorem rel_one_eps_matters : Near.rule 1 1 3 4 1 1 ≠ Near.rule 0 1 3 4 1 1 := by decide
-- claim 2: f′ = 0 is fine (the rule at e′ = f′ = 0 reads 0 ≤ 0, and says nothing about ε = 1)
theorem f_zero_fine : (Near.rule 0 0 3 9 11 4 = true → Near.rule 4 4 3 9 11 4 = true) := by decide
