/-! v0+42 KNOWN-BAD (L148): two FALSE claims about eigenvector error. Both must be rejected by `decide`. -/
namespace TiltBad
/-- false: "an eigenvector's error is at most the matrix's error": zero gap (g 0) and zero coupling (η 0), yet the tilt t = 1 solves
    η·t² + g·t = η (0 = 0); the eigenvector is undetermined, so it can sit anywhere while the matrix error is 0 -/
theorem tilt_le_coupling : 0 * 1 * 1 + 0 * 1 = 0 → 1 ≤ 0 := by decide
/-- false: "the tilt is bounded by η over the matrix's SIZE (not its gap)": η 4, gap 6, tilt 1/2, but ‖H‖ 12: 12 · 1 ≤ 4 · 2 fails -/
theorem tilt_le_coupling_over_size : 4 * 1 * 1 + 6 * 1 * 2 = 4 * 2 * 2 → 12 * 1 ≤ 4 * 2 := by decide
end TiltBad
