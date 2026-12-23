import Dot
/-! KnownBad75 (v0+74): the three monotonicities misread. Both are false; decide must reject both. -/
-- claim 1: a larger ε keeps the catch (a quarter too loose, caught at ε = 1/5, rel = 1/2, still caught at ε = 1)
theorem larger_eps_keeps : Near.rule 1 1 5 4 1 2 = true := by decide
-- claim 2: rel above 1 changes nothing (caught at ε = 1, rel = 2, K = 3/4, so still caught at the smaller ε = 0)
theorem rel_above_one_fine : (Near.rule 1 1 3 4 2 1 = true → Near.rule 0 1 3 4 2 1 = true) := by decide
