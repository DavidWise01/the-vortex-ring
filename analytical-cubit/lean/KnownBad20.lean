/-! KnownBad20 (v0+19, L74): "a residual is as exact as its own size". Units of 1e-11: residual 10000 (1e-7), inputs ±100 (1e-9). Both FALSE. -/
/-- false: input errors of +100 and −100 leave the residual at 10000 -/
theorem keeps_value : ((10000 + 100) - (0 - 100) : Int) = 10000 := by decide
/-- false: the worst-case error 2·100 fits inside 10000 × 1e-9 (which is 0 in these units) -/
theorem relative_error : (2 * 100 : Nat) ≤ 10000 / 1000000000 := by decide
