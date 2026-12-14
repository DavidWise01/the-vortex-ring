import AxisSwirl
/-! Known-bad for v0+23 (two FALSE claims; each must be an error). -/
/-- FALSE: the measured depth rates 74, 44, 32 (×10) are rising -/
theorem bad_rates_rise : 74 < 44 ∧ 44 < 32 := by decide
/-- FALSE: a blow-up law with T* = 1000, β = 74·(1000−437) also fits the 600-window rate 44 -/
theorem bad_law_fits_both : 44 * (1000 - 600) = 74 * (1000 - 437) := by decide
