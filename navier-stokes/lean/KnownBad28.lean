import AxisSwirl
-- known-bad v0+38: two false claims; both must fail
-- (1) the equal-spacing middle candidate is exact for lines on the Q3 cells (1, 2, 1): the line x gives −3, not 0
theorem bad_q3_line : -(-((1:Int)*(1+2+2)) + 0) + 5*(-(1*2) + 0) + 2*(1*1 + 0) = 0 := by decide
-- (2) exact for lines ⇒ exact for quadratics: widths 4, 2, 1 satisfy p + 2s = 3q, but x² (6× averages 104, 8, 2) gives −60, not 0
theorem bad_line_to_quad : -(104:Int) + 5 * 8 + 2 * 2 = 0 := by decide
