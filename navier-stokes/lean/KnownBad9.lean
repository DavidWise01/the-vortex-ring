import AxisSwirl
/-! Known-bad for v0+19 (two FALSE claims; each must be an error). -/
open SteadyRate
/-- FALSE: kept exactly, the measured steady shrink reaches zero by step 22 -/
theorem bad_exact_collapses : exact 1314 935 22 = 0 := by decide
/-- FALSE: on the 1024 grid the same steady shrink never runs out (still > 0 after 75 steps; it hits 0 at step 75) -/
theorem bad_grid_never_runs_out : 0 < onGrid 935 1000 75 1314 := by decide
