import AxisSwirl
open Conserve
-- known-bad v0+29: drop symmetry and the smoothing can ADD energy. L = [[0,1],[-1,0]], ψ = (1,0), ρ = −Lψ = (0,1):
-- Σ ψ_k (Lρ)_k = ψ_0·(L_01·ρ_1) = 1. Both claims below must fail.
def Lsk (k l : Nat) : Int := if k = 0 ∧ l = 1 then 1 else if k = 1 ∧ l = 0 then -1 else 0
theorem bad_skew_L_never_adds : S 2 (fun k => (if k = 0 then (1 : Int) else 0) * S 2 (fun l => Lsk k l * (if l = 1 then 1 else 0))) ≤ 0 := by decide
theorem bad_square_sum_negative : S 2 (fun k => ((if k = 0 then (3 : Int) else 1)) * (if k = 0 then 3 else 1)) < 0 := by decide
