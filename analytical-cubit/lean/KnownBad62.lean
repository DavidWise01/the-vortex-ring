import Dot
/-! KnownBad62 (v0+61): "a second fixture catches a change to the first fixture's own value". Two concrete claims that a test reading only
fixture 2 answers differently when fixture 1 changes. Both are false; decide must reject both. -/
-- claim 1: fixture 1's length 130 made 131, read through fixture 2's six missing lines
theorem second_sees_first : (fun p : Nat × Nat => p.2 == 6) (130, 6) ≠ (fun p : Nat × Nat => p.2 == 6) (131, 6) := by decide
-- claim 2: fixture 1's base 10 made 11, read through fixture 2's base 0.5 (as halves: 1)
theorem second_sees_first_too : (fun p : Nat × Nat => p.2 == 1) (10, 1) ≠ (fun p : Nat × Nat => p.2 == 1) (11, 1) := by decide
