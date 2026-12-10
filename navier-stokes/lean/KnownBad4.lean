import AxisSwirl
open AxisSwirl
-- known-bad v0+3: each of these is false and must NOT compile
-- false: the height limit alone (1/2) is not the 2D safe step at the axis
theorem bad_half_is_2d_safe : (4*1*1 - 1 : Int) * 2 = (16*1*1 - 2) * 1 := by decide
-- false: the 2D step 1/4 is NOT safe next to the axis
theorem bad_quarter_safe : 0 ≤ RadialAxial.stepQuarter 1 0 0 0 := by decide
-- false: the limits do NOT simply add (3/8 + 1/2 is not the rule)
theorem bad_limits_add : (16*1*1 - 2 : Int) * 8 = (4*1*1-1) * (3 + 4) := by decide
-- false: the parallel rule with the wrong height pull (1 instead of 2 neighbours)
theorem bad_one_neighbour (i : Int) : 16*(i*i) - 2 = 8*(i*i) + 1*(4*(i*i) - 1) := by omega
