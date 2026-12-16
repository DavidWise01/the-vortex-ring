/- KNOWN-BAD · analytical cubit v0+16 · both claims FALSE, each must be rejected (exactly 2 errors). -/
import Dot
open LandingOrder

/-- FALSE: the cosine (twice as steep at the landing) spends longer near it -/
theorem cosine_longer : T 2 8 > T 1 8 := by decide

/-- FALSE: the time near the landing doesn't depend on how steep it is -/
theorem steepness_free : T 2 8 = T 1 8 := by decide
