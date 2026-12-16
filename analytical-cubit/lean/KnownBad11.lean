/- KNOWN-BAD · analytical cubit v0+10 · both claims FALSE, each must be rejected (exactly 2 errors). -/
import Dot
open BB1Any

/-- FALSE: the reflection of n_3φ lands on +s (c = 1, s = 1: it lands on (4, −4), not (4, 4)) -/
theorem lands_on_plus : refl 1 1 (1*1*1 - 3*1*(1*1)) (3*(1*1)*1 - 1*1*1) = (4, 4) := by decide

/-- FALSE: reflecting n_2φ = (c² − s², 2cs) across n_φ also gives n_−φ (c = 0, s = 1: it gives (1, 0), not (0, −1)) -/
theorem double_also : refl 0 1 (0*0 - 1*1) (2*(0*1)) = (0, -1) := by decide
