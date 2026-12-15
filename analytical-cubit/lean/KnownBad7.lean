/- KNOWN-BAD · analytical cubit v0+6 · both claims FALSE, each must be rejected (exactly 2 errors). -/
import Dot
open DotV1 DotV2 DotV3 DotV4 DotV5 DotV6

/-- FALSE: one spin-flip-tunnel step keeps the (0,2) singlet inside the room (no weight on r) -/
theorem so_step_keeps_room : iter Hso 1 bw5 0 = 0 := by decide

/-- FALSE: one gradient step gives the singleton's ud entry the value 0 (it gives d·1 = 1) -/
theorem gradient_step_does_nothing : iter (Hall 0 0 1 0) 1 sg5 1 = 1 - 1 := by decide
