/-! known-bad v0+56 file for v0+55: "adding a line can make an any-line check fail". Both must be rejected by decide. -/
theorem add_front_fails : ((5 :: [3, 7]).any (· == 7)) = false := by decide
theorem add_end_fails : (([3, 7] ++ [5]).any (· == 7)) = false := by decide
