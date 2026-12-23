import Dot
/-! KnownBad78 (v0+77): the hinge misread. Both are false; decide must reject both. -/
-- claim 1: the hinge works with f = 0 (e = f = 0 reads 0 ≤ 0 and is caught; e′ = 4, f′ = 0 is missed)
theorem f_zero_hinge : (Near.rule 0 0 7 9 2 4 = true → Near.rule 4 0 7 9 2 4 = true) := by decide
-- claim 2: R ≤ D can be dropped (rel = 2, K = 3/4: caught at ε = 1, missed at the smaller ε = 0)
theorem drop_rd : (Near.rule 1 1 3 4 2 1 = true → Near.rule 0 1 3 4 2 1 = true) := by decide
