import Dot
/-! KnownBad72 (v0+71): the threshold misread. Both are false; decide must reject both. -/
-- claim 1: the threshold is 1 + ε at every rel: ε = 1/5 catches a tenth at rel = 1/2 exactly when K ≥ 1 + ε (11·5 ≥ 6·10)
theorem one_plus_eps : Near.rule 1 5 11 10 1 2 = decide ((5 + 1) * 10 ≤ 11 * 5) := by decide
-- claim 2: rel doesn't matter: a tenth, ε = 1/5, rel = 0 against rel = 1/2
theorem rel_free : Near.rule 1 5 11 10 0 1 = Near.rule 1 5 11 10 1 2 := by decide
