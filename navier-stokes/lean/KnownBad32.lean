import AxisSwirl
-- known-bad v0+42: two false claims; both must fail
-- (1) the ψη face term is ≤ 0 whenever F·s ≥ 0 (as the η² one is): F = s = 1, η_a − η_b = 1, ψ_b − ψ_a = 1 gives 1
theorem bad_energy_like_enstrophy : (1:Int) * (1 * 1) * 1 ≤ 0 := by decide
-- (2) an MC face never leans downwind: φ = 2 gives s = 1 − 2 = −1
theorem bad_mc_never_downwind : (0:Int) ≤ 1 - 2 := by decide
