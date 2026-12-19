import Dot
/-! v0+48 KNOWN-BAD (L167): "the exit flip is never a no-op", in Python's real exit rule. Two FALSE instances; `decide` must reject both.
(In the rec's 0/None model the sentence is true: ExitFlip.rec_flip_moves.) -/
namespace ExitFlipBad
open ExitFlip
/-- false: flipping sys.exit(256) changes the status (both are 0) -/
theorem flip_256_moves : status (flip (.int 256)) ≠ status (.int 256) := by decide
/-- false: flipping sys.exit("") changes the status (both are 1) -/
theorem flip_empty_moves : status (flip (.other false)) ≠ status (.other false) := by decide
end ExitFlipBad
