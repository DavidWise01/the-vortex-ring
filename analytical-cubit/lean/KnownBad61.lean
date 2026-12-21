import Dot
/-! KnownBad61 (v0+60): "a count tells which row moved". Two concrete claims that a test of the count separates removing the last named
line from removing the second last. Both are false (each moves one row); decide must reject both. -/
open Chain
-- claim 1: "the count is 1" separates them, with three named lines
theorem count_tells : (fun c : Nat => c == 1) (count (removeLast 3)) ≠ (fun c : Nat => c == 1) (count (removeSecondLast 3)) := by decide
-- claim 2: "the count is even" separates them, with five named lines
theorem count_tells_too : (fun c : Nat => c % 2 == 0) (count (removeLast 5)) ≠ (fun c : Nat => c % 2 == 0) (count (removeSecondLast 5)) := by decide
