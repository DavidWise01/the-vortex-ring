import Dot
/-! KnownBad69 (v0+68): "a tenth too loose is caught". Two concrete claims: within loosened by K = 11/10 is seen by the outside
probe. Both are false; decide must reject both. -/
-- claim 1: rel = 1/2
theorem tenth_caught_half : Loose.rule 11 10 1 2 = true := by decide
-- claim 2: rel = 0
theorem tenth_caught_zero : Loose.rule 11 10 0 1 = true := by decide
