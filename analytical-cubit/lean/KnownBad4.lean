/- KNOWN-BAD · analytical cubit v0+3 · both claims FALSE, each must be rejected (exactly 2 errors). -/
import Dot
open DotV1 DotV2 DotV3

/-- FALSE: a transverse uniform field keeps g inside the block (it does not: it carries T0 into T+ and T-) -/
theorem transverse_keeps_g : mv5 Hx t05 0 = 0 ∧ mv5 Hx t05 3 = 0 := by decide

/-- FALSE: the gradient leaves the singleton alone -/
theorem gradient_spares_singlet : ∀ i, mv5 (Hall 0 0 1 0) sg5 i = 0 := by decide
