/- KNOWN-BAD · analytical cubit v0+8 · both claims FALSE, each must be rejected (exactly 2 errors). -/
import Dot
open BB1

/-- FALSE: φ = 90° also cancels (4 cos φ = 0, 4 sin φ = 4 in ℤ[√1]); the x error is 1024, not 0 -/
theorem ninety_cancels : errx 1 ⟨0, 0⟩ ⟨0, 4⟩ = ⟨0, 0⟩ := by decide

/-- FALSE: φ = 120° also cancels (4 cos φ = −2, 4 sin φ = 2√3 in ℤ[√3]); the x error is −1024, not 0 -/
theorem one_twenty_cancels : errx 3 ⟨-2, 0⟩ ⟨0, 2⟩ = ⟨0, 0⟩ := by decide
