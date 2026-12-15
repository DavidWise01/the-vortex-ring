import AxisSwirl
-- known-bad v0+37: two false claims; both must fail
-- (1) the blend is still exact when ONE candidate is off by one (A = 1, 1, 1; d = 1, 1, 1; G = 0; n2 = 1)
theorem bad_one_off : (1:Int) * 0 * (1 * 1) + 1 * 0 * (1 * 1) + 1 * 1 * (1 * 1) = (1 + 1 + 1) * 0 * (1 * 1 * 1) := by decide
-- (2) the outer candidate p0 is exact for CUBICS too: x³ on unit cells, ×12 averages −195, −45, −3, face value 0
theorem bad_p0_cubic : (2:Int) * (-195) - 7 * (-45) + 11 * (-3) = 0 := by decide
