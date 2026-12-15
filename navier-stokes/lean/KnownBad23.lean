import AxisSwirl
-- known-bad v0+33: two false claims; both must fail
-- (1) a grid that folds back (x = 0, 2, 1) still has a positive east denominator at corner 1: (2 + 1)·(1 − 2)·((1 − 2) + (2 − 0)) = −3
theorem bad_folded_grid_ok : (0 : Int) < (2 + 1) * (1 - 2) * ((1 - 2) + (2 - 0)) := by decide
-- (2) the axis corner itself has positive radius
theorem bad_axis_positive : (0 : Int) < 4 * 0 := by decide
