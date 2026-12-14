import AxisSwirl
open Conserve
-- known-bad v0+27: two false claims about the exchange; both must fail
theorem bad_no_wall_needed : ∀ p h : Nat → Int, S 1 (fun j => (p (j + 1) - p j) * h j) = - S 1 (fun j => p (j + 1) * (h (j + 1) - h j)) := by
  intro p h; simp [S]; omega
theorem bad_sign_flip_ok : S 2 (fun j => (((if j = 1 then (1 : Int) else 0)) - (if j = 0 then 0 else (if j = 1 then 1 else 0))) * 1) = 1 := by decide
