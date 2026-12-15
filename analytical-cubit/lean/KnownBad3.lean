/- KNOWN-BAD · analytical cubit v0+2 · both claims FALSE, each must be rejected (exactly 2 errors). -/
import Dot
open DotV1 DotV2

/-- FALSE: the switch (t = 1, e = 0) kills the singleton -/
theorem switch_kills_singleton : ∀ i, mv5 (H5 1 0) sg5 i = 0 := by decide

/-- FALSE: with same-sign tunnelling, T0 is still untouched -/
theorem same_sign_kills_g : ∀ i, mv5 Hsame t05 i = 0 := by decide
