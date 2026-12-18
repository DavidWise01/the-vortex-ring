/-! v0+41 KNOWN-BAD (L145): two FALSE claims about biased errors. Both must be rejected by `decide`. -/
namespace BiasedBad
/-- false: "random signs bound biased rounding": four errors of +1 (all one way), sum 4; the random-walk bound √N·e = √4·1 = 2 -/
theorem sqrt_bound_holds : [1, 1, 1, 1].sum ≤ 2 * 1 := by decide
/-- false: "the sum of same-sign errors is at most the largest one": 1 + 1 + 1 against 1 -/
theorem sum_le_max : [1, 1, 1].sum ≤ 1 := by decide
end BiasedBad
