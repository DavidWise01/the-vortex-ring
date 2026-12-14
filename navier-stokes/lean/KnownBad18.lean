import AxisSwirl
open Conserve
-- known-bad v0+28: two false claims; both must fail
theorem bad_symmetric_form_zero : S 1 (fun k => S 1 (fun l => (1 : Int) * 1 * (if k = l then 1 else 0))) = 0 := by decide
theorem bad_rk2_shrinks : (2 - 1 * 1 : Int) ^ 2 + 4 * (1 * 1) < 4 := by decide
