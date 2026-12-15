import AxisSwirl
open Conserve
-- known-bad v0+32: drop "off-diagonals ≥ 0" and the claim fails. A = [[0,-1],[-1,0]] (symmetric, row sums −1 ≤ 0),
-- x = (1,-1): xᵀAx = +2. Both claims below must fail.
def Abad (k l : Nat) : Int := if k ≠ l then -1 else 0
theorem bad_rowsum_enough : S 2 (fun k => S 2 (fun l => Abad k l * ((if k = 0 then (1 : Int) else -1) * (if l = 0 then 1 else -1)))) ≤ 0 := by decide
theorem bad_square_negative : (-3 : Int) * (-3) < 0 := by decide
