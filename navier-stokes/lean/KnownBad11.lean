import AxisSwirl
/-! Known-bad for v0+21 (two FALSE claims; each must be an error). -/
/-- FALSE: the straight-line end time depends on the earliest sample (here: two series, different first samples) -/
theorem bad_end_time_remembers : LastDrop.lastTwo ([5000] ++ [2629, 1685]) ≠ LastDrop.lastTwo ([9999] ++ [2629, 1685]) := by decide
/-- FALSE: moving the last reading from the side strip to the peak leaves the end time within a factor of 3 -/
theorem bad_end_time_stable : 2318 * 25 * 944 ≤ 1685 * 25 * 345 * 3 := by decide
