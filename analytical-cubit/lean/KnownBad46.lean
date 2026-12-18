/-! v0+45 KNOWN-BAD (L157): two FALSE claims about flipping a comparison. Both must be rejected by `decide`. -/
namespace FlipBad
/-- false: "a flipped comparison can leave every answer unchanged": at (0, 0) the two already differ -/
theorem unchanged_at_zero : decide (0 ≤ 0) = decide (0 > 0) := by decide
/-- false: "flipping < to <= changes every answer" (not a negation: they agree at (0, 1)) -/
theorem lt_to_le_changes : decide (0 < 1) ≠ decide (0 ≤ 1) := by decide
end FlipBad
