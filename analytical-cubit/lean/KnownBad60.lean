import Dot
/-! KnownBad60 (v0+59): "a coarser observation catches something the finer one misses". Two concrete claims that the verdict, a function
of the full output, separates progA and progB where the full output's own test does not. Both are false; decide must reject both. -/
open Observe
-- claim 1: reading the verdict, at 0, tells them apart
theorem coarse_sees_it : (fun b : Bool => b) (verdict (progA 0)) ≠ (fun b : Bool => b) (verdict (progB 0)) := by decide
-- claim 2: a negated verdict, at 5, tells them apart
theorem coarse_sees_it_too : (fun b : Bool => !b) (verdict (progA 5)) ≠ (fun b : Bool => !b) (verdict (progB 5)) := by decide
