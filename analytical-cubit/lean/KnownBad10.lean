/- KNOWN-BAD · analytical cubit v0+9 · both claims FALSE, each must be rejected (exactly 2 errors). -/
import Dot
open BB1Sym

/-- FALSE: the relation 2π cos φ = −θ also cancels (θ = 4, π cos φ = −2 satisfies it; the x error is −4) -/
theorem half_relation_cancels : ev ex 4 (-2) 0 = 0 := by decide

/-- FALSE: with the 2π turn along +φ instead of −φ, y still cancels (π sin φ = 1 gives y error 4) -/
theorem wrong_sign_cancels_y : ev (addF (turnY 1 1) (addF (turnY 2 1) (turnY 1 1))) 0 0 1 = 0 := by decide
