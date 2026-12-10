import AxisSwirl
open AxisSwirl
-- false: the push does NOT flip sign with the spin
theorem bad1 (uθ : Field) (i j : Nat) : push (fun a b => -(uθ a b)) i j = -(push uθ i j) := by
  simp [push, gammaSq, circ, Int.mul_neg, Int.neg_mul, Int.neg_neg]
-- false: the rising-only flow is divergence-free
theorem bad2 : DivFree zeroField risingFz := by
  intro i j _; simp [cellDiv, zeroField, risingFz]
