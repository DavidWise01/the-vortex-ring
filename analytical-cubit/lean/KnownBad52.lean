/-! known-bad v0+52 file for v0+51: "one flip is enough to fool the gate". Both must be rejected by decide. -/
def gateKB (word exitOk : Bool) : Bool := word && exitOk
theorem word_flip_fools : gateKB (!false) false = true := by decide
theorem exit_flip_fools : gateKB false (!false) = true := by decide
