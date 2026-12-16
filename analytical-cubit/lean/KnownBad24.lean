/-! KnownBad24 (v0+23, L90): "a verdict survives any input change". Both FALSE. -/
/-- false: margin 4, the input drops by 5 -/
theorem any_change : (4 : Int) - 5 > 0 := by decide
/-- false: margin 4 against a move of 2 on each side (4 in total) leaves 0, not > 0 -/
theorem half_each_side : (4 : Int) - 2 - 2 > 0 := by decide
