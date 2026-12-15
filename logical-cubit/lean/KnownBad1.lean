/- KNOWN-BAD · logical cubit v0 · both claims are FALSE and each must be rejected (exactly 2 errors). -/
import Cubit
open Cubit

/-- FALSE: a one-check palm can name which digit flipped (it sees only "odd") -/
theorem palm_names_the_digit : ∀ i k : Fin 4, i ≠ k →
    psyn (fun j => decide (j = i)) ≠ psyn (fun j => decide (j = k)) := by decide

/-- FALSE: some 2-qubit error is cleared by the lookup -/
theorem some_pair_cleared : ∀ i k : Fin 7, i ≠ k → par (resid (pair i k)) = false := by decide
