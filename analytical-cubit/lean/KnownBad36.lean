/-! v0+35 KNOWN-BAD (L127): two FALSE claims about a calibration factor. Both must be rejected by `decide`. k = 1. -/
namespace CoverMaxBad
/-- false: "a k that covers the average covers every case": drifts 1, 9 (average 5), bounds 5, 5 (average 5): 5 ≤ 1·5, but 9 > 5 -/
theorem average_covers : (1 + 9) ≤ 1 * (5 + 5) → (9 ≤ 1 * 5) := by decide
/-- false: "max d ≤ k·max b means every case is covered": drifts 9, 1 and bounds 1, 9: max 9 ≤ 9, but 9 > 1·1 -/
theorem max_covers_each : max 9 1 ≤ 1 * max 1 9 → 9 ≤ 1 * 1 := by decide
end CoverMaxBad
