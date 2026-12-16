/- KNOWN-BAD · analytical cubit v0+7 · both claims FALSE, each must be rejected (exactly 2 errors). -/
import Dot
open Echo

/-- FALSE: the echo also cancels an error that commutes with the flip (G = [[1,1],[1,1]]): X·G·X·G would be scalar -/
theorem echo_cancels_collinear : mul (mul (mul X (G 1 1)) X) (G 1 1) 0 1 = 0 := by decide

/-- FALSE: the echo still cancels an error that changes between halves (diag(1,2) then diag(1,3)) -/
theorem echo_cancels_drift : mul (mul (mul X (F 1 3)) X) (F 1 2) 0 0 = mul (mul (mul X (F 1 3)) X) (F 1 2) 1 1 := by decide
