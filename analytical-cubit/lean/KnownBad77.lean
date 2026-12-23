import Dot
/-! KnownBad77 (v0+76): RelOne misread. Both are false; decide must reject both. -/
-- claim 1: R = 0 is fine (with R = D = 0 every side is 0, so the rule is true even when q > k)
theorem r_zero_fine : Near.rule 1 1 1 2 0 0 = decide (2 ≤ 1) := by decide
-- claim 2: f + e = 0 is fine (with f = e = 0 every side is 0, so the rule is true even when q > k)
theorem fe_zero_fine : Near.rule 0 0 1 2 3 3 = decide (2 ≤ 1) := by decide
