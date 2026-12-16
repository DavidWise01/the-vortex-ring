/- KNOWN-BAD · analytical cubit v0+12 · both claims FALSE, each must be rejected (exactly 2 errors). -/
import Dot
open FirstOrder SecondOrder

/-- FALSE: on KnownBad12's vectors the mixed terms vanish (they are (−1, −1, 0)) -/
theorem mixed_vanish : mixed ⟨1, 0, 0⟩ ⟨0, 0, 1⟩ ⟨0, 1, 0⟩ ⟨0, 0, 1⟩ = ⟨0, 0, 0⟩ := by decide

/-- FALSE: the cross term is symmetric (x̂ × ŷ = ẑ, ŷ × x̂ = −ẑ) -/
theorem cross_symm : cross ⟨1, 0, 0⟩ ⟨0, 1, 0⟩ = cross ⟨0, 1, 0⟩ ⟨1, 0, 0⟩ := by decide
