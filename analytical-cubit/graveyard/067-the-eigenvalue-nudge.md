# 067 · the eigenvalue nudge: w → w + δ·‖H‖₁·s inside the step (v0+43, calls E1, E2, appended before the run)
WHAT IT WAS: An error that rides along with the rotation: the same eigenvalue error each step for the same H, so it should stay aligned where a lab-frame pattern can't.
KILLED BY: one run at 1×, 4× and 32×: 280×, 132× and 1,040× short; growth p 0.61.
CAUSE: A frequency error moves phases, and S1 reads populations. With δ = ε it's also too small on the leak components. It's the same failure as tombstone 061's phase mode, reached by another route.
REPLACED BY: the measured-error bound for S1 (the closure).
WHY IT'S KEPT: Two separate frequency-error attempts have now failed. Don't try a third without a reason S1's populations would feel it.
