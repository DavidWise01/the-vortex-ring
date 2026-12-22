import Dot
/-! KnownBad71 (v0+70): monotonicity claimed past where it holds. Both are false; decide must reject both. -/
-- claim 1: ε = 1/4 catches whatever 1/5 does (a tenth too loose, rel = 1/2)
theorem quarter_after_fifth : (Near.rule 1 5 11 10 1 2 = true → Near.rule 1 4 11 10 1 2 = true) := by decide
-- claim 2: R past D is fine: k = 1, q = 2, D = 1, R = 3; ε = 1 catches, so ε = 0 would
theorem past_d : (Near.rule 1 1 1 2 3 1 = true → Near.rule 0 1 1 2 3 1 = true) := by decide
