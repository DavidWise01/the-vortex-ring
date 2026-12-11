# the-budget-that-could-not-close  (v0+19, 2026-12-11)
WHAT IT WAS   tests/budget.py: thinning rate split into carry and push shares from width² ~ depth/curvature at the
              trough centre, read from the solver's two terms, following the moving centre.
KILLED BY     Its own closure control: the shares never added up to the measured rate (e.g. −17 vs +5 at t = 0.65).
              A short-step test showed the curvature-width it differentiates jumps 9.3 / 23.6 / −13.6 over 0.0005.
CAUSE         Curvature at a point is read from a quartic fit whose window moves with the width; on a sheet with an
              opposite-sign shoulder and a turning normal, that read is too unsteady to take a time derivative of.
              The planted test (a clean Gaussian) could not see this.
REPLACED BY   tests/switch_budget.py: turn a term off for 40 steps and measure the half-depth width directly. Closes to 0.06.
WHY IT'S KEPT A budget with a closure check refused to report a wrong answer. That is the check working.
