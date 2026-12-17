/-! v0+34 KNOWN-BAD (L124): two FALSE claims about two errors and a slack. Both must be rejected by `decide`. v₀ − bar = s = 10. -/
namespace TwoErrorsBad
/-- false: "each error alone under the slack suffices": |−6| < 10 and |−6| < 10, yet 10 − 6 − 6 = −2 -/
theorem each_alone : (-6 : Int).natAbs < 10 ∧ (-6 : Int).natAbs < 10 ∧ (10 : Int) + (-6) + (-6) > 0 := by decide
/-- false: "the SIGNED sum under the slack suffices": −15 + 0 = −15 < 10, yet 10 − 15 = −5 -/
theorem signed_sum : (-15 : Int) + 0 < 10 ∧ (10 : Int) + (-15) + 0 > 0 := by decide
end TwoErrorsBad
