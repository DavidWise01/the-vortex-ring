/- KNOWN-BAD · analytical cubit v0+15 · both claims FALSE, each must be rejected (exactly 2 errors). -/
import Dot
open TieRule

/-- FALSE: widening a ripple turns a TIE into a LIT (D3 widened from 24 to 50 is still a TIE) -/
theorem widen_unties : verdict 37 50 22 = .LIT := by decide

/-- FALSE: swapping the two results turns D3's TIE into a non-tie -/
theorem swap_unties : verdict (-37) 22 24 = .DEAD := by decide
