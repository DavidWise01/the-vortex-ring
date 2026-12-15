import AxisSwirl
-- known-bad v0+41: two false claims; both must fail
-- (1) the one-step shift lemma without the zero margins: Σ_(k<2) (k+1) = 3, Σ_(k<2) k = 1
theorem bad_shift_no_margin : ArakawaAnyN.s1 (fun x => x + 1) 0 2 = ArakawaAnyN.s1 (fun x => x) 0 2 := by decide
-- (2) the skew survives weighting J(i, j) by ψ at the NEIGHBOUR (i+1, j): these interior values give 64, not 0
theorem bad_shifted_weight : ((-1) * (-3) + (1) * (-1) + (-2) * (-12) + (-2) * (-5) + (2) * (3) + (-2) * (6) + (2) * (17) : Int) = 0 := by decide
