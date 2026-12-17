/-! v0+27 KNOWN-BAD (L103): two FALSE claims about the convergence ratio. Both must be rejected by `decide`. u = a/b. -/
namespace ConvRatioBad
/-- false: "a ratio under ½ means order ≥ 1": u = 9/10 has ratio 729/2710 < ½ (2·729 < 2710), yet 2·9 > 10 (order ≈ 0.15) -/
theorem half_means_order_one : ∀ a < 11, ∀ b < 11, 2 * (a * a * a) < b * b * b + a * (b * b) + a * a * b → 2 * a ≤ b := by decide
/-- false: "exactly first order gives a ratio strictly under 1/14": at u = 1/2, 8 + 4 + 2 = 14, equal -/
theorem first_order_strict : 14 * 1 < 8 + 4 + 2 := by decide
end ConvRatioBad
