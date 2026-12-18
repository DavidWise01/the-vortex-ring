/-! v0+39 KNOWN-BAD (L139): two FALSE claims about conditioning. Both must be rejected by `decide`. -/
namespace ConditioningBad
/-- false: "a small error in P means a small error in every answer read from it": |ΔP| = 1 ≤ e = 1, κ = 1000, the answer moves 1000 -/
theorem small_P_small_answer : 1 ≤ 1 → 1000 ≤ 1000 * 1 → 1000 ≤ 10 := by decide
/-- false: "two readings each with κ ≤ 10 give κ ≤ 10": P moves 1, the first reading 10, the second 100 -/
theorem two_tens_make_ten : 10 ≤ 10 * 1 → 100 ≤ 10 * 10 → 100 ≤ 10 * 1 := by decide
end ConditioningBad
