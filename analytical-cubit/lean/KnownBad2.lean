/- KNOWN-BAD · analytical cubit v0+1 · both claims FALSE, each must be rejected (exactly 2 errors). -/
import Dot
open Dot DotV1

/-- FALSE: the field difference commutes with exchange -/
theorem gradient_commutes : ∀ i j, comm D2 X4 i j = 0 := by decide

/-- FALSE: the uniform field counts the (0,2) singlet as spin up -/
theorem bw_spin_up : Z5 4 4 = 2 := by decide
