import Dot
/-! KnownBad73 (v0+72): rel monotonicity misread. Both are false; decide must reject both. -/
-- claim 1: a larger rel catches less: ε = 1/5 misses a tenth at rel 3/4
theorem larger_rel_misses : Near.rule 1 5 11 10 3 4 = false := by decide
-- claim 2: D = 0 is fine: the rule at D = 0 (R = 0, R·D′ = 0 ≤ R′·0) carries to rel 0
theorem d_zero_fine : (Near.rule 1 5 11 10 0 0 = true → Near.rule 1 5 11 10 0 1 = true) := by decide
