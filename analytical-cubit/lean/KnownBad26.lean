/-! KnownBad26 (v0+25, L97): "machines agree on all features". Both FALSE: at level 4 they differ. -/
def m1 (x i : Nat) : Nat := 10 * i + x
def m2 (x i : Nat) : Nat := if x = 4 then 10 * i + x + 1 else 10 * i + x
/-- false: they differ at level 4 -/
theorem all_features : ∀ x < 6, ∀ i < 3, m1 x i = m2 x i := by decide
/-- false: at level 4, input 1: 14 vs 15 -/
theorem at_level_4 : m1 4 1 = m2 4 1 := by decide
