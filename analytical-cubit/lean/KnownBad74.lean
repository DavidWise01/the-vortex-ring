import Dot
/-! KnownBad74 (v0+73): looseness misread. Both are false; decide must reject both. -/
-- claim 1: a quarter too loose slips there (ε = 1/5, rel = 1/2)
theorem quarter_slips : Near.rule 1 5 5 4 1 2 = false := by decide
-- claim 2: q = 0 is fine: the rule at q = 0 (true for every k) carries to k = 0, q = 1 (0·1 ≤ 0·0)
theorem q_zero_fine : (Near.rule 1 5 0 0 1 2 = true → Near.rule 1 5 0 1 1 2 = true) := by decide
