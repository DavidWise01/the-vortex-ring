/-! v0+32 KNOWN-BAD (L118): two FALSE claims about one-direction round-off. Both must be rejected by `decide`. -/
namespace OneWayBad
/-- false: "the total stays within √N·ε": 4 errors of 1 sum to 4, but √4·1 = 2 -/
theorem within_sqrt : ([1, 1, 1, 1] : List Nat).sum ≤ 2 := by decide
/-- false: "for every N, (N·ε)² ≤ N·ε²", the random-walk bound squared, with ε = 1: fails from N = 2 -/
theorem square_bound : ∀ N < 10, (N * 1) * (N * 1) ≤ N * (1 * 1) := by decide
end OneWayBad
