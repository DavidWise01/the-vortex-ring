import Dot
/-! KnownBad70 (v0+69): the probe at (1 + ε)·edge, claimed to catch more than it does. Both are false; decide must reject both. -/
-- claim 1: ε = 1/5 catches a tenth too loose at rel = 0 (1.1 < 1.2)
theorem fifth_tenth_zero : Near.rule 1 5 11 10 0 1 = true := by decide
-- claim 2: ε = 1/4 catches a tenth too loose at rel = 1/2
theorem quarter_tenth_half : Near.rule 1 4 11 10 1 2 = true := by decide
