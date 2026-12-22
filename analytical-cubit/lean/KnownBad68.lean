import Dot
/-! KnownBad68 (v0+67): "a step and a half always crosses". Two concrete claims: the broken check's step and a half is outside the
edge. Both are false; decide must reject both. -/
-- claim 1: the probe class, rel = 1/2
theorem always_crosses_half : Step.within 5 1 2 = false := by decide
-- claim 2: exactly at rel = 1/3, the edge itself
theorem always_crosses_third : Step.within 7 1 3 = false := by decide
