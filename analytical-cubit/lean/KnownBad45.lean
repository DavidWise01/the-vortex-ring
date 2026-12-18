/-! v0+44 KNOWN-BAD (L154): two FALSE claims about a charge cut to 32 bits. Both must be rejected by `decide`. -/
namespace FuelBad
/-- false: "a charge cut to 32 bits never undercharges" (at 2³² + 3 the cut charge equals the work) -/
theorem never_undercharges : (2^32 + 3) % 2^32 = 2^32 + 3 := by decide
/-- false: "the shortfall is at most 1" -/
theorem shortfall_small : (2^32 + 3) - (2^32 + 3) % 2^32 ≤ 1 := by decide
end FuelBad
