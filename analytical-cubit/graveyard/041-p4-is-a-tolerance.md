# 041 · "v0+11 P4 grows because of minimize_scalar's tolerance; at xatol 1e-7 it settles" (v0+29 call G4)
WHAT IT WAS: The one growing verdict that really does come from a search with a tolerance (bounded Brent, default xatol 1e-5, moves ~1e-5). The call was that 100× tighter would settle it.
KILLED BY: the run. At xatol 1e-7 the peak position moves 3.0e-6, 1.9e-6, 9.2e-6 from 1×→8×→16×→32×: order −2.26, still growing.
CAUSE: The moves matched the tolerance's size, so I took that as the cause. A flat-topped peak does the same thing: an error ε in the height moves the argmax by about √ε, whatever the search's tolerance. (AMBER: not measured.)
REPLACED BY: an open question, recorded: measure P4's height error at each step and check whether the position moves by its square root.
WHY IT'S KEPT: Two causes can give moves of the same size. Matching the size isn't evidence of the cause.
