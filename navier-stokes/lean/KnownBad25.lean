import AxisSwirl
-- known-bad v0+35: two false claims; both must fail
-- (1) the width-aware middle candidate is exact for CUBICS too: x³ on equal unit cells, ×12 averages −45, −3, 3,
--     face value 0. The weights (2 with a minus sign, 10, 4) give 10·(−3) + 4·3 = −18 against 0 + 2·(−45) = −90
theorem bad_cubic : (10:Int) * (-3) + 4 * 3 = 0 + 2 * (-45) := by decide
-- (2) the denominator can drop its (q + s) factor: with c = 1 on unit cells, 10·6 + 4·6 = 84 but 6·6 + 2·6 = 48
theorem bad_den : WidthAware.n0 1 1 1 * 6 + WidthAware.np 1 1 1 * 6 = 6 * ((1 + 1) * (1 + 1 + 1)) + WidthAware.nm 1 1 1 * 6 := by decide
