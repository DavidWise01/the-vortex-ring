import AxisSwirl
-- known-bad v0+26: two false claims about the limiter cap; both must fail
theorem bad_old_cap_always_safe : ∀ d d' p : Int, 0 < d → 0 < d' → 0 ≤ p → p * (d + d') ≤ 4 * d * 1 → p ≤ 2 * 1 := by
  intro d d' p _ _ _ _; omega
theorem bad_new_cap_overshoots : (2 : Int) * 0 + 2 > 2 * 1 := by decide
