import Dot
/-! KnownBad65 (v0+64): "seen somewhere means seen where it landed". Two concrete claims: a fault that some run notices is noticed by
the run it landed on. Both are false; decide must reject both. -/
-- claim 1: runs 0 and 1, only run 1 notices, the fault landed on run 0
theorem somewhere_is_here : ([0, 1].any (fun n => n == 1)) = true → ((0 : Nat) == 1) = true := by decide
-- claim 2: runs 2 and 3, only run 3 notices, the fault landed on run 2
theorem somewhere_is_here_too : ([2, 3].any (fun n => n == 3)) = true → ((2 : Nat) == 3) = true := by decide
