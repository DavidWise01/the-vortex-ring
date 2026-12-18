/-! v0+38 KNOWN-BAD (L136): two FALSE claims about one bound for two error laws. Both must be rejected by `decide`. -/
namespace TwoLawsBad
/-- false: "a bound on steps alone covers one long leap": N 1 step, k 10, step error 0, leap error 500 (A = 1000) -/
theorem steps_cover_leap : 0 ≤ 10 * 1 → 0 + 500 ≤ 10 * 1 := by decide
/-- false: "covering the sum covers each term's own bound": d₁ 15, d₂ 0, N 1, A 1, k 10: 15 ≤ 20, but 15 > 10 -/
theorem sum_covers_each : 15 + 0 ≤ 10 * (1 + 1) → 15 ≤ 10 * 1 := by decide
end TwoLawsBad
