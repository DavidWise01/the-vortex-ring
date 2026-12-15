/- KNOWN-BAD · analytical cubit v0 · both claims FALSE, each must be rejected (exactly 2 errors). -/
import Dot
open Dot

/-- FALSE: the singlet is mirror-symmetric -/
theorem singlet_symmetric : ∀ i, mv SW sg i = sg i := by decide

/-- FALSE: T+ is blind to a uniform field -/
theorem tp_blind : ∀ i, mv Z2 tp i = 0 := by decide
