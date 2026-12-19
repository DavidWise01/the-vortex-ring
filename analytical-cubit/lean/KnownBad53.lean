/-! known-bad v0+53 file for v0+52: "flipping the exit alone from (true, true) still passes", and
    "`and` and `or` already differ at (true, true)". Both must be rejected by decide. -/
def gateKB53 (word exitOk : Bool) : Bool := word && exitOk
theorem exit_flip_still_passes : gateKB53 true (!true) = true := by decide
theorem and_or_differ_at_TT : (true && true) ≠ (true || true) := by decide
