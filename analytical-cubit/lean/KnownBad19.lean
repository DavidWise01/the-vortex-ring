/-! KnownBad19 (v0+18, L70): "rounding always makes machines agree". Both claims are FALSE and `decide` must reject both. -/
/-- false: 19 and 20 are within 10 but straddle the boundary at 20 -/
theorem always_agree : ∀ x < 30, ∀ y < 30, x ≤ y → y - x < 10 → x / 10 = y / 10 := by decide
/-- false: 9 and 10 round alike -/
theorem nine_ten : (9 : Nat) / 10 = 10 / 10 := by decide
