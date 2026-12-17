/-! v0+36 KNOWN-BAD (L130): two FALSE claims about a 1%-of-the-bar clearance. Both must be rejected by `decide`. -/
namespace SameSideBad
/-- false: "1% of the bar is always safe": bar 1000, value 1001 (slack 1, under 1%), change −5 (under 1%) lands at 996, under the bar -/
theorem one_percent_always_safe : 100 * 5 < 1000 → 1001 - 5 > 1000 := by decide
/-- false: "a change under 1% of the bar means the slack is at least 1% of it": change 1, value 1001, bar 1000, slack 1 -/
theorem small_change_big_slack : 100 * 1 < 1000 → 100 * (1001 - 1000) ≥ 1000 := by decide
end SameSideBad
