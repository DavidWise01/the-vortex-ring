import AxisSwirl
open Carry
-- known-bad v0+5: each of these is false and must NOT compile
-- false: with a leaking wall (flux 1 in at the left of a 2-cell row), the total is still kept
theorem bad_leaky_wall : tsum (fun i => (if i = 0 then (1:Int) else 0) - 0) 2 = 0 := by decide
-- false: the non-flux form moves the 1 → 0 step
theorem bad_nonflux_moves : Shock.nonflux 1 0 ≠ 0 := by decide
-- false: ψ-built fluxes pile up in some cell (a cell with net inflow 1)
theorem bad_piles_up : ∃ a b c d : Int, ((d - c) - (b - a)) + ((-(d - b)) - (-(c - a))) = 1 := by
  exact ⟨0, 0, 0, 1, by decide⟩
-- false: on a ring whose seam does not match (F n ≠ F 0) the flux form still keeps the total
theorem bad_seam : tsum (fun i => (fun k => (k:Int)) i - (fun k => (k:Int)) (i+1)) 3 = 0 := by decide
