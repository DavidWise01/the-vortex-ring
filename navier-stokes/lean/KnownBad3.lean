import AxisSwirl
open AxisSwirl
-- false: at i = 1 the two pulls are equal (they are 2 and 2/3)
theorem bad_equal_pulls : (2*(1:Int)) * (2*1 + 1) = (2*1) * (2*1 - 1) := by decide
-- false: the far-away step (κ = 1/2) is safe next to the axis
theorem bad_half_step_safe : 0 ≤ stepHalf 0 1 0 := by decide
-- false: the safe step at the axis is 1/2, not 3/8
theorem bad_axis_step_is_half : (4 * (1*1) - 1 : Int) * 2 = 1 * (8 * (1*1)) := by decide

/-- known-bad 4: a "rotation" that does nothing fixes every point, so center_null must FAIL -/
def rotBad (p : Int × Int) : Int × Int := p
theorem bad_center_null (p : Int × Int) : rotBad p = p ↔ p = (0, 0) := by
  obtain ⟨x, y⟩ := p
  simp only [rotBad, Prod.mk.injEq]
  omega
