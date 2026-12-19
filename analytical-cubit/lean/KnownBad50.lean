import Dot
/-! v0+49 KNOWN-BAD (L171): "an `and` chain flipped to `or` still evaluates every check". Two FALSE instances; `decide` must reject both. -/
namespace ChecksBad
open Checks
/-- false: after a passing first check, an `or` chain evaluates both of two more checks -/
theorem or_two : evaluated false true [true, true] = 2 := by decide
/-- false: after a passing first check, an `or` chain evaluates a failing check -/
theorem or_failing : evaluated false true [false] = 1 := by decide
end ChecksBad
