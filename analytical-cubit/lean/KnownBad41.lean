/-! v0+40 KNOWN-BAD (L142): two FALSE claims about threshold readings. Both must be rejected by `decide`. -/
namespace JumpBad
/-- false: "a reading that moved 0 under a small nudge can't move under a slightly bigger one": x 10, t 12, nudge 1 (no move), nudge 2 (moves) -/
theorem still_at_one_still_at_two : (10 + 1 ≥ 12) = (10 ≥ 12) → (10 + 2 ≥ 12) = (10 ≥ 12) := by decide
/-- false: "a distance at least the nudge is enough": x 10, t 12, nudge 2 = the distance, and the reading flips -/
theorem distance_ge_nudge_enough : 12 - 10 ≥ 2 → ¬ (10 + 2 ≥ 12) := by decide
end JumpBad
