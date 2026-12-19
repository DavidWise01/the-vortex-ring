# 089 · "drift_screen's reached lines hide ≥ 10 never-run sub-expressions" (call B3, v0+50)
WHAT IT WAS: my expectation that instruction-level marks would move at least 10 of drift_screen's 133 code-marked mutants to N.
KILLED BY: the re-mark: 3 moved (the failure text, and both `else 1` constants of the exit).
CAUSE: drift_screen's printed f-strings mostly hold one-sided conditionals whose both sides run somewhere on the real record ('yes' if … else 'NO: …' is the exception, and it is one of the 3). Line coverage was already nearly exact for this file.
REPLACED BY: the measured count. Instruction marks matter most in failure branches, which is where they moved 8 of 8 candidates across the four scripts.
WHY IT'S KEPT: A finer instrument doesn't always find more. Here it found exactly the cases it was built for, and no others.
