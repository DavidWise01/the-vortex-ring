import Dot
/-! KnownBad82 (v0+81): the ceiling misread. Both are false; decide must reject both. -/
-- claim 1: the floor instead of the ceiling (B = 2, f·(q − k)·D = 3: floor 1 says caught at e = 1; the rule: 12 > 11, missed)
theorem floor_not_ceiling : Near.rule 1 1 1 2 8 3 = decide (1 * ((2 - 1) * 3) / (1 * 8 - 2 * 3) ≤ 1) := by decide
-- claim 2: the ceiling without B > 0 (k·R = q·D = 6, B = 0: Nat division by 0 reads 0 and says caught; the rule: 36 > 33, missed)
theorem ceiling_at_zero : Near.rule 5 1 1 2 6 3 = decide ((1 * ((2 - 1) * 3) + (1 * 6 - 2 * 3) - 1) / (1 * 6 - 2 * 3) ≤ 5) := by decide
