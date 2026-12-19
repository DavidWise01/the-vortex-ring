/-! known-bad v0+54 file for v0+53: "a prefix that never reaches the pin still holds every run since the pin".
    Runs 9 7 5 3 newest first, pin 5. The first one (9) and the first two (9, 7) never reach past the pin. Both must be rejected by decide. -/
theorem first_one_holds_seven : 7 ∈ [9, 7, 5, 3].take 1 := by decide
theorem first_two_hold_five : 5 ∈ [9, 7, 5, 3].take 2 := by decide
