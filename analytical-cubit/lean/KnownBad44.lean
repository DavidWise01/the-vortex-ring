/-! v0+43 KNOWN-BAD (L151): two FALSE claims about the propagator's error near a small gap. Both must be rejected by `decide`. -/
namespace CancelBad
/-- false: "a small gap makes the propagator's error large": gap 1, coupling 3, step 1, tilt 3, split 1 satisfy both premises, yet the
    error T·P = 3 is NOT above η·S·D = 3 -/
theorem small_gap_big_error : 1 * 3 ≤ 3 * 1 → 1 ≤ 1 * 1 → 3 * 1 > 3 * 1 * 1 := by decide
/-- false: "the error doesn't grow with the step": coupling 1, gap 1, tilt 1, step 5, split 5 satisfy both premises, but T·P = 5 > η·S = 1 -/
theorem error_ignores_step : 1 * 1 ≤ 1 * 1 → 5 ≤ 1 * 5 → 1 * 5 ≤ 1 * 1 := by decide
end CancelBad
