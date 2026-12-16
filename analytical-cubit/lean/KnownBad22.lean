/-! KnownBad22 (v0+21, L82): "a finer step never changes the answer" and "a nonzero step has zero error bound". Both FALSE. -/
/-- false: left-endpoint sums of n² over [0, 4): width 2 → 0·2 + 4·2 = 8; width 1 → 0 + 1 + 4 + 9 = 14 -/
theorem finer_same : (0 * 0 * 2 + 2 * 2 * 2 : Nat) = 0 * 0 + 1 * 1 + 2 * 2 + 3 * 3 := by decide
/-- false: x 3, j 2 gives 9, not 0 -/
theorem zero_bound : (3 * 3 * 2 / 2 : Nat) = 0 := by decide
