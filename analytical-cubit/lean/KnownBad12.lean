/- KNOWN-BAD · analytical cubit v0+11 · both claims FALSE, each must be rejected (exactly 2 errors). -/
import Dot
open FirstOrder

/-- FALSE: the second-order cross term is additive too (push and hum pieces, step 1 × step 2) -/
theorem second_order_adds :
    cross (vadd ⟨1, 0, 0⟩ ⟨0, 0, 1⟩) (vadd ⟨0, 1, 0⟩ ⟨0, 0, 1⟩) =
    vadd (cross ⟨1, 0, 0⟩ ⟨0, 1, 0⟩) (cross ⟨0, 0, 1⟩ ⟨0, 0, 1⟩) := by decide

/-- FALSE: the first-order error ignores step order (swap the push kicks of steps 2 and 4) -/
theorem order_free : err frames push = err frames [⟨0, 0, 0⟩, ⟨1, 4, 0⟩, ⟨0, 0, 0⟩, ⟨2, 3, 0⟩] := by decide
