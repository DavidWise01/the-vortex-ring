/-! KnownBad23 (v0+22, L86): "convergence means the next halving moves nothing" and "three more halvings reach exactly 0". Both FALSE. -/
/-- false: the move at nper 8000 → 16000 is 67 (6.7e-4), not 0 -/
theorem moves_nothing : (67 : Nat) = 0 := by decide
/-- false: 67 / 2³ = 8, not 0 -/
theorem three_halvings : (67 : Nat) / 2 ^ 3 = 0 := by decide
