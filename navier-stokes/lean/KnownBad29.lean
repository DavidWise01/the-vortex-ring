import AxisSwirl
-- known-bad v0+39: two false claims; both must fail
-- (1) the plain (width-weighted) energy leaks on stretched widths: but the rate does not even involve the widths — u = (1, 2, 0) gives 0
theorem bad_plain_leaks : (1:Int) * (2 - 0) + 2 * (0 - 1) + 0 * (1 - 2) ≠ 0 := by decide
-- (2) the K-energy is neutral on the stretched widths (1, 1, 2) too: it is −3
theorem bad_weighted_neutral : 2 * ((3*1 + (-1)*2 + (-1)*0) * (2 - 0)) + 2 * (((-1)*1 + 3*2 + (-1)*0) * (0 - 1)) + ((-1)*1 + (-1)*2 + 3*0) * (1 - 2) = (0:Int) := by decide
