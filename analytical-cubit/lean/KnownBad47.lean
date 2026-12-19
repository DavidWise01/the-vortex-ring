import Dot
/-! v0+46 KNOWN-BAD (L160): "if the chosen set changes, the count changes". Two FALSE instances; both must be rejected by `decide`. -/
namespace CountBad
open Count
/-- false: one of two chosen, swapped, still one of two -/
theorem two_cases : ones ([true, false].map not) ≠ ones [true, false] := by decide
/-- false: jump_sim's 6-of-12, swapped, changes the count -/
theorem jump_sim_count_moves : ones ([true,true,true,true,true,true,false,false,false,false,false,false].map not)
    ≠ ones [true,true,true,true,true,true,false,false,false,false,false,false] := by decide
end CountBad
