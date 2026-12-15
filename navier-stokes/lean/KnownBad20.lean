import AxisSwirl
-- known-bad v0+30: two false claims; both must fail
-- (1) the v0+24 point form 1/h² ∓ 1/(2rh) is symmetric: unit spacing, r = 1 and 2 gives 1/2 vs 5/8, cross-multiplied 1·8 vs 5·2
theorem bad_point_form_symmetric : (1 : Int) * 8 = 5 * 2 := by decide
-- (2) the faces are NOT shared: corner 1's west midpoint differs from corner 0's east midpoint
theorem bad_faces_not_shared : Symmetric.westMid (fun n => (n : Int) * 3) 1 ≠ Symmetric.eastMid (fun n => (n : Int) * 3) 0 := by decide
