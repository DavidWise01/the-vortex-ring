/-! known-bad v0+55 file for v0+54: "adding one line keeps the counts equal" (and its mirror, dropping a named one).
    Both must be rejected by decide. -/
theorem add_keeps : List.count 1 (1 :: [2, 3]) = List.count 1 [2, 3] := by decide
theorem drop_keeps : List.count 2 ([2, 3].erase 2) = List.count 2 [2, 3] := by decide
