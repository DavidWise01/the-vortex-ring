# 033 · "Ripple falls as T_R^−4.1 with ramp length" (v0+14 A1, on fits; v0+22 K4)
WHAT IT WAS: The v0+14 power law of ripple against ramp length, −3.86 on its first anchors and −4.12 after rounding (v0+17b), re-measured on envelopes in v0+19 as −4.01 and called "the law survives the instrument change".
KILLED BY: the v0+22 re-score at nper 8000. The same sinusoid fit gives −3.30 at the converged step. The envelope law moves only −4.01 → −3.86.
CAUSE: The fit measured the π/Δ line (029), which v0+20 showed is mostly a step artifact. Its slope inherited the integrator's error. The envelope, dominated by the physical 2π/Δ line, barely moved.
REPLACED BY: the envelope law at the converged step, −3.86. Every results file is now labelled with its step (records/steps.json).
WHY IT'S KEPT: "Two instruments agree" (fit −4.12, envelope −4.01) was taken as confirmation. They agreed because both were computed at the same wrong step.
