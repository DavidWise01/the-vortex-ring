import Dot
/-! v0+47 KNOWN-BAD (L163): "some list with more than half chosen keeps its count when swapped". Two FALSE instances; `decide` must reject both. -/
namespace CountBad2
open Count
/-- false: two of three chosen, swapped, still two -/
theorem two_of_three : ones ([true, true, false].map not) = ones [true, true, false] := by decide
/-- false: the one-case list, chosen, swapped, still one -/
theorem one_of_one : ones ([true].map not) = ones [true] := by decide
end CountBad2
