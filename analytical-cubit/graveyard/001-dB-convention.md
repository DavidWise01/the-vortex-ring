# 001 · ham(J, B, dB) with dB·(S1z − S2z)  (died 2026-12-15, v0)

WHAT IT WAS   the simulator's gradient term: the full ΔB multiplied the left-minus-right spin.
KILLED BY     call A4: the closed-form singlet–T0 levels missed the numeric ones by up to 2.5.
CAUSE         two fields B_left, B_right give B_left S1z + B_right S2z = B̄(S1z+S2z) + (ΔB/2)(S1z−S2z).
              The half was dropped.
REPLACED BY   0.5·dB·SZD, with ΔB = B_left − B_right stated in the docstring.
WHY IT'S KEPT the factor of 2 is the most common slip in two-spin work; the closed form caught it only
              because the formula and the code were written separately.
