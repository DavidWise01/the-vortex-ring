import Dot
/-! KnownBad66 (v0+65): "adding mutants never lowers the score". Two concrete claims: adding new mutants leaves k/n where it was or
raises it. Both are false; decide must reject both. -/
-- claim 1: v0+64's 15 new mutants, 3 caught, didn't lower 716/913
theorem never_lowers_this_turn : ¬ Denom.lowers 716 913 3 15 := by decide
-- claim 2: one new uncaught mutant doesn't lower 1/2
theorem never_lowers_small : ¬ Denom.lowers 1 2 0 1 := by decide
