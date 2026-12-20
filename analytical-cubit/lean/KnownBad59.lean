/-! known-bad v0+58 file for v0+58: "a check that reads only the verdict line sees every changed failure message". Self-contained
    copies of Observe's two programs (no import). Each claim says the verdict-only check tells them apart; both must be rejected by decide. -/
def progAKB (n : Nat) : Bool × Nat := (n == 0, n)
def progBKB (n : Nat) : Bool × Nat := (n == 0, n + 7)
theorem verdict_sees_it : (progAKB 3).1 ≠ (progBKB 3).1 := by decide
theorem verdict_sees_it_too : (progAKB 0).1 ≠ (progBKB 0).1 := by decide
