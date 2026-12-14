# focus-to-stop-energy-loss  (v0+25 recommendation 1, killed v0+26)
WHAT IT WAS   The plan: bunch the live solver's cells at the sheet, as the gated solver does, to stop the energy loss.
KILLED BY     Call F2 (0.70 at t = 2.15 focused vs 0.84 uniform) and the t = 0.82 comparison (0.913 vs 0.910).
CAUSE         The energy is lost all over the can, not at the sheet: uniform N = 192 cuts the loss from 0.090 to 0.052;
              halving the time step does nothing. Bunching takes cells away from where the loss happens.
REPLACED BY   Kept the focused grid for what it is good for (a 2.2x deeper, better resolved peak to t = 0.82) as the
              default, with a uniform toggle and a badge after t = 0.82. Energy is next turn's problem, attacked as smearing.
WHY IT'S KEPT The recommendation was mine and sounded obvious. The diagnosis runs are the part worth keeping.
