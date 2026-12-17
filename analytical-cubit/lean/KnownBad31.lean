/-! v0+30 KNOWN-BAD (L112): two FALSE claims about rounding. Both must be rejected by `decide`. Grid 10 units (m = 5), then 1000 (m = 500). -/
namespace RoundJumpBad
def rnd (m x : Nat) : Nat := (x + m) / (2 * m) * (2 * m)
/-- false: "points at most 1 apart round at most 1 apart": 14 and 15 round to 10 and 20 -/
theorem close_stays_close : ∀ x < 30, rnd 5 (x + 1) - rnd 5 x ≤ 1 := by decide
/-- false: "rounding keeps shrinking moves shrinking": 1492, 1504, 1498, 1501 move 12, 6, 3; rounded they move 1000, 1000, 1000 -/
theorem shrink_survives : rnd 500 1498 - rnd 500 1501 ≤ 6 ∧ rnd 500 1504 - rnd 500 1498 < rnd 500 1504 - rnd 500 1492 := by decide
end RoundJumpBad
