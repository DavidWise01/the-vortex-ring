/- KNOWN-BAD · analytical cubit v0+13 · both claims FALSE, each must be rejected (exactly 2 errors). -/
import Dot
open FirstOrder SecondOrder

/-- FALSE: the mixed term vanishes when only the SECOND slot's hum is off (h′ = 0 but h ≠ 0): cross(h, p′) survives -/
theorem one_slot_enough : mixed ⟨1, 0, 0⟩ ⟨0, 0, 1⟩ ⟨0, 1, 0⟩ vzero = vzero := by decide

/-- FALSE: a vector crossed with itself is nonzero -/
theorem self_cross_nonzero : cross ⟨1, 2, 3⟩ ⟨1, 2, 3⟩ = ⟨1, 0, 0⟩ := by decide
