import AxisSwirl
-- known-bad v0+40: two false claims; both must fail
-- (1) the J⁺⁺ term ALONE (no Arakawa average) is ψ-skew too: these interior values give Σψ·J⁺⁺ = -18, not 0
theorem bad_jpp_skew : ((-2) * (((1) - (0)) * ((-2) - (0)) - ((0) - (0)) * ((0) - (0))) + (0) * (((2) - (0)) * ((-2) - (2)) - ((-2) - (-2)) * ((0) - (0))) + (-2) * (((-1) - (0)) * ((0) - (-2)) - ((0) - (0)) * ((2) - (0))) + (1) * (((-1) - (-2)) * ((0) - (0)) - ((2) - (0)) * ((2) - (2))) + (2) * (((-2) - (0)) * ((2) - (0)) - ((-1) - (1)) * ((-1) - (-2))) + (-1) * (((-1) - (-2)) * ((0) - (0)) - ((0) - (2)) * ((-2) - (-2))) + (-1) * (((0) - (1)) * ((-1) - (0)) - ((-2) - (0)) * ((0) - (0))) + (-2) * (((0) - (2)) * ((-2) - (2)) - ((-1) - (-1)) * ((0) - (0))) + (-1) * (((0) - (-1)) * ((0) - (-1)) - ((0) - (-2)) * ((0) - (2))) : Int) = 0 := by decide
-- (2) the area cancels even if the energy were weighted by a DIFFERENT area than the one M_t divides by (a = 2, weight 3, J = 6, ψ = 1)
theorem bad_area_mismatch : (1:Int) * ((-6) / 2 * 3) = -(1 * 6) := by decide
