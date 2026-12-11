import AxisSwirl
/-! Known-bad for v0+20 (two FALSE claims; each must be an error). -/
/-- FALSE: in the measured case, the fixed window crosses halfway after only 4 late steps (where resolution ran out) -/
theorem bad_window_sees_it_in_4 : 13 * 8 + 4 * 22 ≥ (13 + 4) * 15 := by decide
/-- FALSE: a jump in the last k steps raises the window total by k·Δ PLUS one more Δ -/
theorem bad_total_rises_extra : Carry.tsum (FitWindow.jumped (fun _ => 8) 14 13) (13 + 4) = Carry.tsum (fun _ => 8) (13 + 4) + 5 * 14 := by decide
