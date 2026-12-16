/-! KnownBad21 (v0+20, L78): "rounded addition is associative" and "rounded addition loses nothing". Both FALSE. -/
def rnd (n : Nat) : Nat := if n < 10 then n else if n < 100 then n / 10 * 10 else n / 100 * 100
def radd (a b : Nat) : Nat := rnd (a + b)
/-- false: the grouping changes the total -/
theorem assoc_rounded : radd (radd 5 6) 90 = radd 5 (radd 6 90) := by decide
/-- false: 5 ⊕ 96 rounds to 100 -/
theorem loses_nothing : radd 5 96 = 101 := by decide
