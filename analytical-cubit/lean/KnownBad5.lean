/- KNOWN-BAD · analytical cubit v0+4 · both claims FALSE, each must be rejected (exactly 2 errors). -/
import Dot
open DotV1 DotV2 DotV3 DotV4

/-- FALSE: total S_z commutes with a transverse uniform field -/
theorem sz_commutes_transverse : ∀ i j, commZ Hx i j = 0 := by decide

/-- FALSE: total S_z commutes with spin-flip tunnelling -/
theorem sz_commutes_spin_orbit : ∀ i j, commZ Hso i j = 0 := by decide
