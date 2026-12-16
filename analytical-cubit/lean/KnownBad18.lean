/- KNOWN-BAD · analytical cubit v0+17 · both claims FALSE, each must be rejected (exactly 2 errors). -/
import Dot
open TimeBudget

/-- FALSE: more time at the end costs nothing elsewhere: the landing raised from 3 to 5, the rest unchanged, still totals 9 -/
theorem free_landing : total [5, 5, 1] = 9 := by decide

/-- FALSE: the total stays 9 when the landing slice is raised by 2 and the rest left as it was -/
theorem budget_ignored : total (setAt [3, 5, 1] 0 5) = total [3, 5, 1] := by decide
