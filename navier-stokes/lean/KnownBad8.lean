import AxisSwirl
open Carry
-- known-bad v0+9: each is false and must NOT compile
-- false: a regrid where one old cell sends out only part of what it held still keeps the total
theorem bad_leaky_regrid : tsum (fun j => tsum (fun i => (if i = 0 ∧ j = 0 then (1:Int) else if i = 1 ∧ j = 1 then 2 else 0) * (5:Int)) 2) 2 = 2 * tsum (fun _ => (5:Int)) 2 := by decide
-- false: copying values point by point onto a grid with different cell sizes keeps the total (old cells 1,1; new 2 wide)
theorem bad_point_copy : (3:Int)*1 + 3*1 = 3*2 + 3*2 := by decide
