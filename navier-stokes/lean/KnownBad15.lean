import AxisSwirl
open Conserve
-- known-bad v0+25: two false claims about conservation; both must fail
theorem bad_hole_is_harmless : S2 1 1 (fun i j => (0 : Int) - (((if i + 1 = 1 then 1 else 0) - 0) + (0 - 0))) = 0 := by decide
theorem bad_telescope_keeps_inner : S 3 (fun i => ((i + 1 : Nat) : Int) - (i : Int)) = 0 := by decide
