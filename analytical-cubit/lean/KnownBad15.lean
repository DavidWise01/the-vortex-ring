/- KNOWN-BAD · analytical cubit v0+14 · both claims FALSE, each must be rejected (exactly 2 errors). -/
import Dot
open DetourPhase

/-- FALSE: the two-middle-turn path has k = 1 (it has 2: the v0+13 Q1/Q2 mistake) -/
theorem one_turn : rate [0, 1, 1, 0] = 1 := by decide

/-- FALSE: cutting the outer turns changes the detour's phase (the detour never crosses them: Q7) -/
theorem outer_counts : rate [1, 0, 0, 1] = 2 := by decide
