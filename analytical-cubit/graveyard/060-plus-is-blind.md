# 060 · "an all-+1 nudge is a pure rescale, so it can't move a peak position read off a normalised curve" (v0+41 flag 1 and call F3)
WHAT IT WAS: The reason "plus" was demoted to a diagnostic before any run: scaling every element by (1 + δ) only rescales the state.
KILLED BY: v0+41: plus moves v0+5 S1 by 2.55e-11, 0.37 of fixed mode's 6.87e-11, not under a tenth.
CAUSE: The scale isn't uniform across a run. The nudge is δ·(1 + ‖H‖·Δt), which differs from step to step as H changes along the sweep, so the scaling factor varies with the swept parameter. That reshapes the curve, and the peak moves.
REPLACED BY: plus recorded as a mode like the others (S1 ratio 600), not as blind.
WHY IT'S KEPT: "A rescale is invisible" is true only when the rescale is the same everywhere. Here it wasn't, and the norm weighting I'd added myself in v0+39 is what made it vary.
