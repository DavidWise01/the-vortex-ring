import AxisSwirl
/-! Known-bad for v0+22 (two FALSE claims; each must be an error). -/
/-- FALSE: 86 resolvable strips of 5 cells fit in 1536's 426-cell band -/
theorem bad_86_fit : 86 * 5 ≤ 426 := by decide
/-- FALSE: three side-by-side strips of width 4 fit in 11 cells (starts 0, 4, 8 end at 12) -/
theorem bad_three_in_eleven : 3 * 4 ≤ 11 := by decide
