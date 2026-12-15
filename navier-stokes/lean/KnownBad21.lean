import AxisSwirl
-- known-bad v0+31: two false claims; both must fail
-- (1) an UNcentred z-coefficient (north uses k⁺, south also uses k⁺ of its own corner) is symmetric: spacings 1 then 2:
--     north(0)·w = 1/(1·1), south(1)·w = 1/(2·1)  ⇒  1·2 = 1·1 is false
theorem bad_uncentred_z_symmetric : (1 : Int) * 2 = 1 * 1 := by decide
-- (2) on a stretched column the shared face has two different spacings
theorem bad_spacing_differs : Symmetric.westH (fun n => ((n * n : Nat) : Int)) 2 ≠ Symmetric.eastH (fun n => ((n * n : Nat) : Int)) 1 := by decide
