import AxisSwirl
-- known-bad v0+34: two false claims; both must fail
-- (1) the single candidate p0 is exact for cubics (it is only third order): x³, ×240: 2A₋₂ − 7A₋₁ + 11A₀ = −1980, but 6F = 180
theorem bad_p0_cubic : 2 * (-2040 : Int) - 7 * (-300) + 11 * 0 = 6 * 30 := by decide
-- (2) the uniform p1 is exact on the stretched cells
theorem bad_stretched_ok : 3 * (-7 + 5 * 1 + 2 * 7 : Int) = 18 * 1 := by decide
