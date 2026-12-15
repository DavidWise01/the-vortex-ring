import AxisSwirl
-- known-bad v0+36: two false claims; both must fail
-- (1) a ZERO linear weight still gives a positive weight (d0 = 0: A0 = 0)
theorem bad_zero_d : 0 < WenoZ.A0 0 1 1 1 1 3 := by decide
-- (2) with ε = 0 and every β = 0 the weights can still be normalised (they are all 0: the division is 0/0)
theorem bad_eps0 : 0 < WenoZ.A0 1 0 0 0 0 3 + WenoZ.A1 6 0 0 0 0 3 + WenoZ.A2 3 0 0 0 0 3 := by decide
