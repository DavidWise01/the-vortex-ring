/-! v0+26 KNOWN-BAD (L100): two FALSE claims about the tie rule's margin. Both must be rejected by `decide`. Units of 0.1·m with m = 40. -/
namespace TieComposeBad
/-- false: "moves under m/2 each suffice": three moves of 19 (< 20 = m/2) against a margin of 40 leave 40 − 57 < 0 -/
theorem under_half_each : (40 : Int) - 19 - 19 - 19 > 0 := by decide
/-- false: "ΔP moving by m/2 can't flip it when the floors also move by m/2": 40 − 20 − 20 = 0 is a TIE, not LIT -/
theorem half_and_half : (40 : Int) - 20 - 20 > 0 := by decide
end TieComposeBad
