/-! known-bad v0+57 file for v0+56: "the centring constant c changes the numerator", on pairs (1,5),(3,7) with the first
    column centred at m = 2 (Σ(a − m) = 0). Both must be rejected by decide. -/
def numKB (m c : Int) : List (Int × Int) → Int
  | [] => 0
  | p :: t => (p.1 - m) * (p.2 - c) + numKB m c t
theorem c_changes_it : numKB 2 0 [(1, 5), (3, 7)] ≠ numKB 2 1000 [(1, 5), (3, 7)] := by decide
theorem c_changes_it_too : numKB 2 (-3) [(1, 5), (3, 7)] ≠ numKB 2 7 [(1, 5), (3, 7)] := by decide
