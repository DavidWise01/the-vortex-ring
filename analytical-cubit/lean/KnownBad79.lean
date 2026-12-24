import Dot
/-! KnownBad79 (v0+78): the triple with the hinge misread. Both are false; decide must reject both. -/
-- claim 1: 0 < D can be dropped (R = D = 0 reads 0 ≤ 0 and is caught; the moved rule is missed)
theorem d_zero_fine : (Near.rule 10 1 2 10 0 0 = true → Near.rule 6 6 6 10 2 9 = true) := by decide
-- claim 2: 0 < q can be dropped (q = 0 reads 0 ≤ … and is caught; k·q′ ≤ k′·q holds as 0 ≤ 0; the moved rule is missed)
theorem q_zero_fine : (Near.rule 7 5 0 0 0 9 = true → Near.rule 3 4 4 4 7 8 = true) := by decide
