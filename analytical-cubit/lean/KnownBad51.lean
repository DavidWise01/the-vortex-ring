import Dot
/-! v0+50 KNOWN-BAD (L174): "the floor binds for some out-of-band value". Two FALSE instances with band [1, 10]; `decide` must reject both. -/
namespace FloorBad
/-- false: at o = 11 (above the band) the floor binds -/
theorem binds_above : max (max ((1 : Int) - 11) (11 - 10)) 0 ≠ max (max ((1 : Int) - 11) (11 - 10)) (-1) := by decide
/-- false: at o = 0 (below the band) the floor binds -/
theorem binds_below : max (max ((1 : Int) - 0) (0 - 10)) 0 ≠ max (max ((1 : Int) - 0) (0 - 10)) (-1) := by decide
end FloorBad
