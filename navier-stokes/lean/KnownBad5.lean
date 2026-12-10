import AxisSwirl
-- known-bad v0+4: each of these is false and must NOT compile
-- false: a step with denominator 8q² + 5p² (bigger than safe) still keeps every weight ≥ 0
theorem bad_bigger_uneven_step (p q : Int) : 6*(q*q) + 2*(q*q) + 3*(p*p) + 3*(p*p) ≤ 8*(q*q) + 5*(p*p) := by omega
-- false: the plain form alone is energy-neutral on the ring [1, 2, 0]
theorem bad_plain_conserves : Carry.plain 0 1 2 + Carry.plain 1 2 0 + Carry.plain 2 0 1 = 0 := by decide
-- false: the flux form alone is energy-neutral on the ring [1, 2, 0]
theorem bad_flux_conserves : (1*(2*2 - 0*0)) + (2*(0*0 - 1*1)) + (0*(1*1 - 2*2)) = (0:Int) := by decide
-- false: on an OPEN line (no wrap-around) the skew term is still energy-neutral: [1, 2, 3, 0]
theorem bad_open_line : Carry.cell 1 2 3 + Carry.cell 2 3 0 = 0 := by decide
