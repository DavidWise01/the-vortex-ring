/- KNOWN-BAD · analytical cubit v0+5 · both claims FALSE, each must be rejected (exactly 2 errors). -/
import Dot
open DotV1 DotV2 DotV3 DotV4 DotV5

/-- FALSE: spin-flip tunnelling keeps S_z = 0 states at S_z = 0 (it does not commute; here v = the (0,2) singlet) -/
theorem so_keeps_room : mv5 Z5 (mv5 Hso (fun i => if i.val = 4 then 1 else 0)) 0 = 0 := by decide

/-- FALSE: S_z · v = 0 forces v = 0 (the room is not empty: the singleton lives there) -/
theorem room_is_empty : (∀ i, mv5 Z5 sg5 i = 0) → sg5 1 = 0 := by decide
